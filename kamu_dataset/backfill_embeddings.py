"""Fill in mood-search embeddings after loading the demo dataset.

1. Restaurants: calls the embed-restaurant Edge Function for every
   restaurant whose vibe_embedding is null (the stale-embedding trigger
   nulls it whenever the vibe or facilities change, so this is also the
   "refresh" path). With --vibe-only it re-embeds EVERY restaurant from the
   vibe description alone; that is only for the search test's baseline,
   run the normal mode afterwards to put the real embeddings back.
2. Chunks (--chunks): calls embed-chunks with a bigger batch until nothing
   is waiting. The batch size is a request parameter, so the cron job's own
   default (10) is never changed and there is nothing to restore.

Safe to stop and re-run: normal mode only picks up rows that still have no
embedding; --vibe-only keeps a list of finished ids in --checkpoint.

Usage (local stack; keys from `supabase status`):
  python kamu_dataset/backfill_embeddings.py --url http://127.0.0.1:54321 \
      --service-key <service_role key> [--vibe-only] [--chunks]
"""

import argparse
import json
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


def call(url: str, key: str, body: dict | None = None, method: str = "POST"):
    data = None if body is None else json.dumps(body).encode()
    request = urllib.request.Request(
        url,
        data=data,
        method=method,
        headers={
            "Authorization": f"Bearer {key}",
            "apikey": key,
            "Content-Type": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            return response.status, json.loads(response.read() or b"null")
    except urllib.error.HTTPError as error:
        return error.code, json.loads(error.read() or b"null")


def restaurant_ids(base: str, key: str, missing_only: bool) -> list[str]:
    ids, offset = [], 0
    while True:
        query = "select=id&order=id"
        if missing_only:
            query += "&vibe_embedding=is.null"
        status, rows = call(
            f"{base}/rest/v1/restaurants?{query}&limit=1000&offset={offset}",
            key,
            method="GET",
        )
        if status != 200:
            sys.exit(f"Could not list restaurants: {status} {rows}")
        ids += [row["id"] for row in rows]
        if len(rows) < 1000:
            return ids
        offset += 1000


def embed_restaurants(args) -> None:
    checkpoint = Path(args.checkpoint)
    done: set[str] = set()
    if args.vibe_only and checkpoint.exists():
        done = set(checkpoint.read_text().split())

    todo = [
        rid
        for rid in restaurant_ids(args.url, args.service_key, not args.vibe_only)
        if rid not in done
    ]
    mode = "vibe only" if args.vibe_only else "vibe + facilities"
    print(f"restaurants to embed ({mode}): {len(todo)}")

    def one(rid: str):
        body = {"restaurant_id": rid, "vibe_only": args.vibe_only}
        status, result = call(
            f"{args.url}/functions/v1/embed-restaurant", args.service_key, body
        )
        return rid, status, result

    failed, started = [], time.time()
    with ThreadPoolExecutor(max_workers=args.workers) as pool, checkpoint.open(
        "a"
    ) as log:
        for count, (rid, status, result) in enumerate(pool.map(one, todo), 1):
            if status == 200:
                if args.vibe_only:
                    log.write(rid + "\n")
                    log.flush()
            else:
                failed.append((rid, status, result))
            if count % 50 == 0:
                print(f"  {count}/{len(todo)} in {time.time() - started:.0f}s")

    print(f"restaurants done in {time.time() - started:.0f}s, failed: {len(failed)}")
    for rid, status, result in failed[:20]:
        print(f"  {rid}: {status} {result}")
    if args.vibe_only and not failed:
        checkpoint.unlink(missing_ok=True)  # finished: next vibe-only run starts over


def embed_chunks(args) -> None:
    started, total, failures = time.time(), 0, 0
    while True:
        batch_started = time.time()
        status, result = call(
            f"{args.url}/functions/v1/embed-chunks",
            args.service_key,
            {"batch_size": args.batch_size},
        )
        if status != 200:
            # A cold start (loading the model) can hit the CPU limit; a retry usually works.
            failures += 1
            if failures > 3:
                sys.exit(f"embed-chunks failed: {status} {result}")
            print(f"  embed-chunks {status}, retrying ({failures}/3)")
            time.sleep(5)
            continue
        failures = 0
        embedded = result["embedded"]
        total += embedded
        print(
            f"  chunks +{embedded} (batch took {time.time() - batch_started:.1f}s,"
            f" total {total})"
        )
        if embedded < args.batch_size:
            break
    print(f"chunks done: {total} in {time.time() - started:.0f}s")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--url", default="http://127.0.0.1:54321")
    parser.add_argument("--service-key", required=True)
    parser.add_argument("--vibe-only", action="store_true")
    parser.add_argument("--chunks", action="store_true")
    parser.add_argument("--batch-size", type=int, default=15)  # function caps at 20
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument(
        "--checkpoint", default=str(Path(__file__).with_name(".vibe_only_done.txt"))
    )
    args = parser.parse_args()
    # Keys pasted from the dashboard sometimes pick up a line break.
    args.service_key = "".join(args.service_key.split())

    if "127.0.0.1" not in args.url and "localhost" not in args.url:
        # The guide's rule: no live-project changes without a checkpoint.
        answer = input(f"{args.url} is not local. Type 'live' to continue: ")
        if answer != "live":
            sys.exit("Stopped.")

    embed_restaurants(args)
    if args.chunks:
        embed_chunks(args)


if __name__ == "__main__":
    main()

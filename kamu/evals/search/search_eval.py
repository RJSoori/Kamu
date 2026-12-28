"""Search-quality test: the 50 searches in kamu_dataset/output/search_tests.csv
run through Kamu's real mood search (the mood-search Edge Function), scored
against the dataset's list of correct restaurants. No Gemini, so it is free
to repeat.

Variants (each run writes results/<variant>.csv; the summary, chart and
failed list are rebuilt from whichever variant files exist):
  vibe_only        embeddings from the vibe description alone. Before running
                   it: python kamu_dataset/backfill_embeddings.py --vibe-only ...
                   and afterwards the normal backfill to restore the real ones.
  vibe_facilities  the real embeddings (vibe + facilities sentence), no filters.
  filters          the same embeddings, plus the filters a user would tick for
                   that search (FILTERS below). Searches without an obvious
                   filter run unfiltered, so they score as in vibe_facilities.

Metrics, per search (mood search returns its top 8):
  hit@5        1 if any correct restaurant is in the top 5.
  precision@5  correct restaurants in the top 5, divided by 5. A search with
               fewer than 5 correct places (e.g. #22, #45) can't reach 1.0.
  MRR          1 / rank of the first correct restaurant in the top 8, else 0.

Usage (local stack; anon key from `supabase status`):
  python kamu/evals/search/search_eval.py --anon-key <key> --variants vibe_facilities filters
"""

import argparse
import json
import urllib.request
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent
TESTS = HERE.parents[2] / "kamu_dataset" / "output" / "search_tests.csv"
RESULTS = HERE / "results"
VARIANTS = ["vibe_only", "vibe_facilities", "filters"]

# The filters a customer would tick in the UI for each search, read off the
# test's own rule. Only clear-cut cases: a named facility, area or price.
# Rules about dishes, cuisine or opening hours have no filter in Kamu.
FILTERS: dict[int, dict] = {
    1: {"facilities": ["reading_corner"]},
    2: {"facilities": ["wifi", "power_outlets"]},
    4: {"facilities": ["pool_table"]},
    5: {"facilities": ["sports_screens", "serves_alcohol"]},
    6: {"facilities": ["board_games"]},
    7: {"facilities": ["resident_cats"]},
    8: {"facilities": ["gaming_pcs"]},
    9: {"facilities": ["karaoke"]},
    10: {"facilities": ["live_music", "serves_alcohol"]},
    11: {"facilities": ["rooftop", "serves_alcohol"]},
    12: {"facilities": ["sea_view"]},
    15: {"facilities": ["mountain_view"]},
    18: {"facilities": ["kids_play_area"]},
    19: {"facilities": ["private_room"]},
    20: {"price": "$"},
    22: {"area": "Nugegoda"},
    33: {"facilities": ["tabletop_grill"]},
    42: {"facilities": ["garden", "pet_friendly"]},
    43: {"facilities": ["buffet"]},
    44: {"facilities": ["sea_view"]},
    45: {"area": "Galle Fort"},
    50: {"facilities": ["pool_table"]},
}


def search(base: str, anon_key: str, body: dict) -> list[dict]:
    request = urllib.request.Request(
        f"{base}/functions/v1/mood-search",
        data=json.dumps(body).encode(),
        headers={
            "Authorization": f"Bearer {anon_key}",
            "apikey": anon_key,
            "Content-Type": "application/json",
        },
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.loads(response.read())["results"]


def score(ranked: list[str], relevant: set[str]) -> dict:
    top5 = ranked[:5]
    first = next((i for i, rid in enumerate(ranked, 1) if rid in relevant), None)
    return {
        "hit@5": int(any(rid in relevant for rid in top5)),
        "precision@5": sum(rid in relevant for rid in top5) / 5,
        "MRR": 1 / first if first else 0.0,
    }


def run_variant(variant: str, tests: pd.DataFrame, base: str, anon_key: str) -> None:
    rows = []
    for test in tests.itertuples():
        body = {"query": test.query}
        if variant == "filters":
            body |= FILTERS.get(test.id, {})
        results = search(base, anon_key, body)
        ranked = [r["id"] for r in results]
        relevant = set(json.loads(test.relevant_restaurant_ids))
        rows.append(
            {
                "id": test.id,
                "query": test.query,
                "rule": test.rule,
                "filters": json.dumps({k: v for k, v in body.items() if k != "query"}),
                **score(ranked, relevant),
                "top5": " | ".join(
                    ("✓ " if r["id"] in relevant else "✗ ") + r["name"] for r in results[:5]
                ),
            }
        )
    RESULTS.mkdir(exist_ok=True)
    pd.DataFrame(rows).to_csv(RESULTS / f"{variant}.csv", index=False)
    print(f"{variant}: {len(rows)} searches saved")


def report() -> None:
    frames = {
        v: pd.read_csv(RESULTS / f"{v}.csv") for v in VARIANTS if (RESULTS / f"{v}.csv").exists()
    }
    metrics = ["hit@5", "precision@5", "MRR"]
    summary = pd.DataFrame({v: f[metrics].mean() for v, f in frames.items()}).T.round(3)
    filtered_ids = list(FILTERS)
    summary["searches"] = [len(f) for f in frames.values()]
    summary["hit@5 (22 filterable searches)"] = [
        round(f[f.id.isin(filtered_ids)]["hit@5"].mean(), 3) for f in frames.values()
    ]
    summary.index.name = "variant"
    summary.to_csv(RESULTS / "summary.csv")
    print(summary.to_string())

    # Failed = no correct place in the top 5, for each variant.
    lines = ["# Failed searches (no correct restaurant in the top 5)", ""]
    for variant, frame in frames.items():
        failed = frame[frame["hit@5"] == 0]
        lines += [f"## {variant}: {len(failed)} of {len(frame)}", ""]
        for row in failed.itertuples():
            lines.append(f"- #{row.id} \"{row.query}\" (rule: {row.rule}). Top 5: {row.top5}")
        lines.append("")
    (RESULTS / "failed_searches.md").write_text("\n".join(lines), encoding="utf-8")

    chart(summary[metrics])


def chart(summary: pd.DataFrame) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    # dataviz reference palette, categorical slots 1-3 (validated all-pairs).
    colors = ["#257de0", "#f47230", "#00b894"]
    labels = {
        "vibe_only": "Vibe only",
        "vibe_facilities": "Vibe + facilities",
        "filters": "Vibe + facilities + filters",
    }
    fig, ax = plt.subplots(figsize=(8, 4.5), dpi=150)
    width = 0.8 / len(summary)
    for i, (variant, values) in enumerate(summary.iterrows()):
        xs = [m + (i - (len(summary) - 1) / 2) * width for m in range(len(values))]
        bars = ax.bar(xs, values, width * 0.92, color=colors[i], label=labels[variant])
        ax.bar_label(bars, fmt="%.2f", padding=2, fontsize=8, color="#191919")
    ax.set_xticks(range(len(summary.columns)), summary.columns, color="#191919")
    ax.set_ylim(0, 1.08)
    ax.set_ylabel("Score (0 to 1)", color="#666666")
    ax.set_title("Kamu mood search on 50 test searches", loc="left", color="#191919")
    ax.grid(axis="y", color="#e6e6e6", linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.tick_params(axis="y", colors="#666666", length=0)
    ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.08), ncol=3, fontsize=8)
    fig.tight_layout()
    fig.savefig(RESULTS / "search_quality.png")
    print(f"chart saved: {RESULTS / 'search_quality.png'}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Kamu search-quality test")
    parser.add_argument("--url", default="http://127.0.0.1:54321")
    parser.add_argument("--anon-key")
    parser.add_argument("--variants", nargs="*", choices=VARIANTS, default=[])
    args = parser.parse_args()

    tests = pd.read_csv(TESTS)
    assert len(tests) == 50, f"expected 50 searches, found {len(tests)}"
    for variant in args.variants:
        run_variant(variant, tests, args.url, args.anon_key)
    report()


if __name__ == "__main__":
    # Self-check of the metric maths.
    assert score(["a", "x", "b"], {"b"}) == {"hit@5": 1, "precision@5": 0.2, "MRR": 1 / 3}
    assert score(["x"] * 8, {"b"}) == {"hit@5": 0, "precision@5": 0.0, "MRR": 0.0}
    main()

"""Phase 1: choose the photos, clean them, split them and report the counts.

Inputs (git-ignored, see README):
  data/raw/food-101/            Food-101, extracted (images/, meta/)
  data/raw/places365/           val_256/, places365_val.txt, categories_places365.txt

Outputs:
  data/prepared/<split>/<class>/<file>.jpg   short side 256, RGB, no EXIF
  data/manifest.csv                          one row per photo
  reports/data_counts.csv, reports/data_summary.md

Splits: Food-101's official test photos are the test split. Validation and
training photos both come from its training part and never overlap. not_food
is split 70/15/15 within each scene type. Exact and near duplicates that
cross splits are dropped from train/val (never from test).

Run: .venv/Scripts/python src/prepare_data.py   (safe to run again)
"""

from __future__ import annotations

import hashlib
import json
import random
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from preprocess import load_rgb, resize_short_side  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "prepared"
FOOD = RAW / "food-101"
PLACES = RAW / "places365"


def load_config():
    classes = yaml.safe_load((ROOT / "config/classes.yaml").read_text(encoding="utf-8"))
    train = yaml.safe_load((ROOT / "config/train.yaml").read_text(encoding="utf-8"))
    not_food = yaml.safe_load((ROOT / "config/not_food.yaml").read_text(encoding="utf-8"))
    return classes, train, not_food


def check_class_list(classes: dict) -> list[str]:
    """The class list comes from the dataset; the config must match it exactly."""
    dataset = (FOOD / "meta/classes.txt").read_text().split()
    configured = list(classes["classes"])
    if configured != dataset + ["not_food"]:
        missing = set(dataset) - set(configured)
        extra = set(configured) - set(dataset) - {"not_food"}
        sys.exit(f"config/classes.yaml doesn't match Food-101: missing {missing}, extra {extra}, or order differs")
    return configured


def choose_food(cfg: dict) -> list[dict]:
    rng = random.Random(cfg["seed"])
    train_lists = json.loads((FOOD / "meta/train.json").read_text())
    test_lists = json.loads((FOOD / "meta/test.json").read_text())
    rows = []
    for label in sorted(train_lists):
        ids = sorted(train_lists[label])
        rng.shuffle(ids)
        # Validation first, so raising train_per_class later keeps the same validation photos.
        val = ids[: cfg["val_per_class"]]
        train = ids[cfg["val_per_class"] : cfg["val_per_class"] + cfg["train_per_class"]]
        for split, chosen in (("val", val), ("train", train), ("test", sorted(test_lists[label]))):
            rows += [
                {"split": split, "label": label, "source": "food101", "place": "food101",
                 "src": str(FOOD / "images" / f"{i}.jpg"), "name": f"{Path(i).name}.jpg"}
                for i in chosen
            ]
    return rows


def choose_not_food(cfg: dict, not_food: dict) -> list[dict]:
    rng = random.Random(cfg["seed"])
    names = {line.split()[0][3:]: int(line.split()[1])
             for line in (PLACES / "categories_places365.txt").read_text().splitlines()}
    by_cat: dict[int, list[str]] = {}
    for line in (PLACES / "places365_val.txt").read_text().splitlines():
        file, cat = line.split()
        by_cat.setdefault(int(cat), []).append(file)

    excluded = set(not_food.get("exclude") or [])
    cats = not_food["categories"]
    per_cat = cfg["not_food_total"] // len(cats)
    n_val = n_test = round(per_cat * 0.15)
    rows = []
    for cat in cats:
        files = sorted(by_cat[names[cat]])
        rng.shuffle(files)
        chosen = [f for f in files if f not in excluded][:per_cat]
        for k, file in enumerate(chosen):
            split = "val" if k < n_val else "test" if k < n_val + n_test else "train"
            rows.append({"split": split, "label": "not_food", "source": "places365",
                         "place": f"places365/{cat}", "src": str(PLACES / "val_256" / file), "name": file})
    return rows


def dhash(image: Image.Image) -> int:
    """64-bit difference hash: near-identical photos get near-identical bits."""
    small = np.asarray(image.convert("L").resize((9, 8), Image.BILINEAR), dtype=np.int16)
    bits = (small[:, 1:] > small[:, :-1]).flatten()
    return int(np.packbits(bits).view(">u8")[0])


def process(row: dict) -> dict:
    dest = OUT / row["split"] / row["label"] / row["name"]
    try:
        raw = Path(row["src"]).read_bytes()
        if dest.exists():
            image = Image.open(dest).convert("RGB")
        else:
            image = resize_short_side(load_rgb(raw), 256)
            dest.parent.mkdir(parents=True, exist_ok=True)
            image.save(dest, "JPEG", quality=92)  # a new file: no EXIF is copied
        return {**row, "path": str(dest.relative_to(ROOT)).replace("\\", "/"),
                "sha256": hashlib.sha256(raw).hexdigest(), "dhash": dhash(image), "error": ""}
    except (OSError, ValueError) as err:
        return {**row, "path": "", "sha256": "", "dhash": 0, "error": str(err)[:200]}


def near_matches(a: np.ndarray, b: np.ndarray, bits: int) -> np.ndarray:
    """For each hash in a: is any hash in b within `bits`? (chunked, numpy only)"""
    hit = np.zeros(len(a), dtype=bool)
    for start in range(0, len(a), 512):
        x = a[start : start + 512, None] ^ b[None, :]
        hit[start : start + 512] = (np.bitwise_count(x) <= bits).any(axis=1)
    return hit


def drop_duplicates(df: pd.DataFrame, bits: int) -> tuple[pd.DataFrame, dict]:
    """Removes train/val photos that duplicate a later split (test beats val beats train)."""
    stats = {}
    keep = df.copy()
    for split, against in (("val", ["test"]), ("train", ["test", "val"])):
        mine = keep[keep.split == split]
        other = keep[keep.split.isin(against)]
        exact = mine.sha256.isin(set(other.sha256))
        near = near_matches(mine.dhash.to_numpy(np.uint64), other.dhash.to_numpy(np.uint64), bits)
        drop = mine.index[exact.to_numpy() | near]
        stats[split] = {"exact": int(exact.sum()), "near_or_exact": len(drop)}
        keep = keep.drop(drop)
    # Exact copies inside train or val add nothing either (test stays as published).
    before = len(keep)
    dup = keep.duplicated(subset=["split", "sha256"]) & keep.split.isin(["train", "val"])
    keep = keep[~dup]
    stats["within_split_exact"] = before - len(keep)
    return keep, stats


def main() -> None:
    classes, cfg, not_food = load_config()
    labels = check_class_list(classes)
    rows = choose_food(cfg) + choose_not_food(cfg, not_food)

    with ProcessPoolExecutor(max_workers=cfg["num_workers"]) as pool:
        done = list(pool.map(process, rows, chunksize=64))
    df = pd.DataFrame(done)
    broken = df[df.error != ""]
    df = df[df.error == ""]

    df, dup_stats = drop_duplicates(df, cfg["near_duplicate_bits"])
    # Dropped duplicates must not linger on disk, or a later run could pick them up.
    kept = set(df.path)
    for path in (OUT).rglob("*.jpg"):
        if str(path.relative_to(ROOT)).replace("\\", "/") not in kept:
            path.unlink()

    df["dhash"] = df.dhash.astype("uint64").map(lambda h: f"{h:016x}")
    df[["path", "split", "label", "source", "place", "sha256", "dhash"]].to_csv(
        ROOT / "data/manifest.csv", index=False)

    counts = df.pivot_table(index="label", columns="split", values="path", aggfunc="count", fill_value=0)
    counts = counts.reindex(labels)[["train", "val", "test"]]
    (ROOT / "reports").mkdir(exist_ok=True)
    counts.to_csv(ROOT / "reports/data_counts.csv")
    places = df[df.source == "places365"].pivot_table(
        index="place", columns="split", values="path", aggfunc="count", fill_value=0)[["train", "val", "test"]]

    food = counts.drop(index="not_food")
    lines = [
        "# Data summary", "",
        "Made by `src/prepare_data.py`. Photos are not in Git.", "",
        f"- Classes: {len(labels)} ({len(labels) - 1} Food-101 dishes + not_food)",
        f"- Photos: {len(df)} (train {int((df.split == 'train').sum())}, val {int((df.split == 'val').sum())}, test {int((df.split == 'test').sum())})",
        f"- Food-101 per dish: train {food.train.min()}-{food.train.max()}, val {food.val.min()}-{food.val.max()}, test {food.test.min()}-{food.test.max()}",
        f"- not_food: train {counts.loc['not_food', 'train']}, val {counts.loc['not_food', 'val']}, test {counts.loc['not_food', 'test']} from {len(places)} Places365 scene types",
        f"- Broken files skipped: {len(broken)}",
        f"- Duplicates dropped (exact / near, Hamming <= {cfg['near_duplicate_bits']}): "
        f"val {dup_stats['val']['exact']}/{dup_stats['val']['near_or_exact']}, "
        f"train {dup_stats['train']['exact']}/{dup_stats['train']['near_or_exact']}, "
        f"exact copies within a split {dup_stats['within_split_exact']}",
        "", "Per-class counts: `reports/data_counts.csv`.", "",
        "## not_food by place (scene type)", "", "| place | train | val | test |", "|---|---|---|---|",
        *[f"| {p} | {r.train} | {r.val} | {r.test} |" for p, r in places.iterrows()], "",
    ]
    if len(broken):
        lines += ["## Broken files", ""] + [f"- {r.src}: {r.error}" for r in broken.itertuples()]
    (ROOT / "reports/data_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[4:11]))


if __name__ == "__main__":
    main()

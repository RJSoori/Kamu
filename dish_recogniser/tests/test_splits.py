"""Proves the splits don't overlap: no file, no identical photo and no near
copy appears in two splits. Reads data/manifest.csv from prepare_data.py."""

import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "data/manifest.csv"

pytestmark = pytest.mark.skipif(not MANIFEST.exists(), reason="run src/prepare_data.py first")


@pytest.fixture(scope="module")
def df():
    return pd.read_csv(MANIFEST, dtype={"dhash": str})


def test_every_photo_is_in_one_split(df):
    assert df.path.is_unique
    assert set(df.split) == {"train", "val", "test"}


def test_no_identical_photo_in_two_splits(df):
    assert (df.groupby("sha256").split.nunique() == 1).all()


def test_no_near_copy_crosses_splits(df):
    bits = yaml.safe_load((ROOT / "config/train.yaml").read_text())["near_duplicate_bits"]
    hashes = {s: np.array([int(h, 16) for h in df[df.split == s].dhash], dtype=np.uint64) for s in ("train", "val", "test")}
    for a, b in (("train", "val"), ("train", "test"), ("val", "test")):
        for start in range(0, len(hashes[a]), 512):
            x = hashes[a][start : start + 512, None] ^ hashes[b][None, :]
            assert not (np.bitwise_count(x) <= bits).any(), f"near copy between {a} and {b}"


def test_food101_test_photos_are_only_the_official_ones(df):
    official = json.loads((ROOT / "data/raw/food-101/meta/test.json").read_text())
    official_ids = {i for ids in official.values() for i in ids}  # "apple_pie/123456"
    food = df[df.source == "food101"]
    ids = food.label + "/" + food.path.map(lambda p: Path(p).stem)
    assert set(ids[food.split == "test"]) <= official_ids  # minus any broken files
    assert not set(ids[food.split != "test"]) & official_ids


def test_every_class_is_in_every_split(df):
    classes = list(yaml.safe_load((ROOT / "config/classes.yaml").read_text(encoding="utf-8"))["classes"])
    for split, group in df.groupby("split"):
        assert set(group.label) == set(classes), split

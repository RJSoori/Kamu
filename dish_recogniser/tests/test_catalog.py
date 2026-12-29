"""Checks the dish catalogue rules in config/classes.yaml."""

import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
CONFIG = yaml.safe_load((ROOT / "config/classes.yaml").read_text(encoding="utf-8"))
DISHES = {k: v for k, v in CONFIG["classes"].items() if k != "not_food"}
BANNED = re.compile(r"\b(delicious|fresh|freshly|homemade|tasty|yummy|best|authentic|halal|vegan|vegetarian|spicy|mild|gluten)\b", re.I)


def test_not_food_has_no_suggestion():
    assert CONFIG["classes"]["not_food"] == {"name": None, "category": None, "description": None}


def test_every_dish_has_a_name_category_and_one_sentence():
    for key, row in DISHES.items():
        assert row["name"] and len(row["name"]) <= 120, key
        assert row["category"] in CONFIG["categories"], key
        assert row["description"].endswith(".") and row["description"].count(". ") == 0, key
        assert len(row["description"]) <= 500, key


def test_no_banned_or_safety_words():
    for key, row in DISHES.items():
        assert not BANNED.search(row["description"]), key


def test_names_are_unique():
    names = [row["name"] for row in DISHES.values()]
    assert len(names) == len(set(names))


def test_categories_match_the_owner_app():
    source = (ROOT.parent / "kamu_restaurants/src/lib/validation/restaurant.ts").read_text(encoding="utf-8")
    block = source[source.index("SUGGESTED_MENU_CATEGORIES = ["):].split("]")[0]
    assert re.findall(r'"([^"]+)"', block) == CONFIG["categories"]

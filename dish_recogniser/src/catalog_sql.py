"""Prints the dish_catalog rows from config/classes.yaml as one SQL upsert.
Paste the output into a new migration when the catalogue changes.

  python dish_recogniser/src/catalog_sql.py > statement.sql
"""

import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def sql_text(value) -> str:
    return "null" if value is None else "'" + str(value).replace("'", "''") + "'"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")  # Windows would write ANSI
    config = yaml.safe_load((ROOT / "config/classes.yaml").read_text(encoding="utf-8"))
    rows = [
        f"  ({sql_text(label)}, {sql_text(r['name'])}, {sql_text(r['category'])}, {sql_text(r['description'])})"
        for label, r in config["classes"].items()
    ]
    print("insert into dish_catalog (label, name, category, description) values\n"
          + ",\n".join(rows)
          + "\non conflict (label) do update set name = excluded.name, category = excluded.category,"
          " description = excluded.description;")


if __name__ == "__main__":
    main()

# Kamu demo dataset: guide for Claude Code

## What this is
A generator and a ready-made dataset of **fictional** Sri Lankan restaurants, for testing and demos.

| File | Contents |
|---|---|
| `output/restaurants.csv` | 500 restaurants: type, cuisine, area, vibe, facilities, noise, price level, hours |
| `output/menu_items.csv` | 5,474 dishes with LKR prices, linked to Food-101 classes where one exists |
| `output/reviews.csv` | 2,740 reviews, about 15% Singlish |
| `output/search_tests.csv` | 50 test searches with the restaurants that count as correct |
| `output/restaurant_types.csv` | The 40 types, their usual facilities and one research link each |
| `output/price_reference.csv` | Price range per dish, marked "published price" or "estimate" |
| `generate_dataset.py`, `types_data.py`, `dishes.py` | The generator. Python standard library only |

Run it again: `python generate_dataset.py --restaurants 500 --seed 42 --out output`

The same seed always gives the same data. The script checks the data and stops if a rule is broken.

## Rules for Claude Code
1. This was written without seeing the Kamu code. Read the current schema, the existing demo load and remove scripts, the RLS policies and the embedding triggers first. Tell me what doesn't match.
2. Work on a new branch from `dev`. Do not run anything on the live Supabase project without asking me.
3. Keep this data separate from real restaurants. It must be removable with one script.
4. Never replace the fictional names with real businesses. Invented vibes or reviews about a real place would be false.

## Tasks
### 1. Compare with the schema
- Map each CSV column to a real column. List anything missing.
- Kamu's project notes do not list a **facilities** field. If there isn't one, propose a migration adding `facilities text[]` (and, if useful, `cuisines`, `noise_level`, `price_level` and `is_demo`). Wait for my approval.
- Convert `opening_hours` to the JSON shape Kamu uses. `null` means closed that day. A closing time earlier than the opening time means it closes after midnight.

### 2. Load the data
- Extend the existing demo load script. Use the given UUIDs and upserts, so running it twice adds nothing.
- Load restaurants first, then menu items, then reviews.
- `reviewer_key` has 200 values. Create demo customers the way the current seed script does.
- Extend the remove script to delete only these demo rows. Test load, load again, then remove.

### 3. Embeddings
- Embed `vibe_description` **plus** `facilities_text`. The vibe text mentions only some facilities, so without this a search for "pool table" will miss places.
- Menu items and reviews create about 8,200 chunks. At 10 a minute that takes about 14 hours. Either let it run overnight, or suggest a safe temporary increase in batch size.
- Check that nothing is left waiting at the end.

### 4. Filters
- Add facility filters to the customer site: Wi-Fi, reading corner, board games, pool table, live music, kids play area, garden, rooftop, sea view, parking.

### 5. Measure search quality
- Write a Python script with Pandas that runs all 50 searches in `search_tests.csv` against Kamu's real search.
- Report hit@5 (is a correct place in the top 5), precision@5 and MRR, and list the failed searches.
- Compare: vibe text only, vibe plus facilities, and vector search plus filters.
- Do not edit the correct answers to improve the score. If one looks wrong, tell me.
- Before trusting the scores, I will check at least 15 of the searches by hand.

## How the data is kept realistic
- Sea, lake and hill views appear only in areas that have them.
- Only places with a bar sell alcohol. Saivar kade menus have no meat, fish or egg.
- Prices inside one restaurant fit together: a cheap kade is cheap across its whole menu, and vegetable kottu never costs more than chicken kottu.
- The menu matches the type: a Jaffna kitchen has crab curry and a surf cafe has smoothie bowls.

## Limits
- The names, vibes, reviews and ratings are invented. A name could match a real business by chance, so check before showing it publicly.
- 62 of the 209 dish price ranges are based on published prices. The other 147 are estimates.
- How common each type and facility is was chosen by judgement. It is not a count of real restaurants.
- Map points are random spots near an area's centre, not real addresses.
- Reviews are built from templates, so some sound alike. The Singlish should be checked by a native speaker.
- Opening hours do not cover Poya days or public holidays.
- Do not use this data to train a model or to claim real-world accuracy.

## First message for Claude Code
> Read GUIDE_FOR_CLAUDE_CODE.md. Do Task 1 only. Show me the column mapping, anything missing from the schema, and your plan for Task 2. Don't change any files yet.

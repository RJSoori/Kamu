# Kamu autopilot progress

Plan: `docs/kamu-autopilot-guide.md`. Branch: `feature/demo-dataset` (from `dev`).

## Continue in a new session

> Read PROGRESS.md and docs/kamu-autopilot-guide.md, then continue from the next unfinished step.

Local Supabase CLI (the npm `npx supabase` package has no Windows binary on
this machine): `C:/Users/Gemini De Silva/AppData/Local/Temp/claude/s/167871014434/scratchpad/supacli/node_modules/@supabase/cli-windows-x64/bin/supabase.exe`.
If that folder is gone: `npm install supabase@3.8.0 @supabase/cli-windows-x64@3.8.0` in any folder.
Docker Desktop must be running. Start the stack from `kamu/`: `supabase.exe start`.

## Job 1: demo dataset + facilities

| Step | Status |
|---|---|
| 1. Check schema, RLS, triggers, seeds, search, hours | Done |
| 2. Migration + pgTAP tests | Committed (d05bff3), not yet run on local Supabase |
| 3. Load / remove scripts | Committed (4c7f702), not yet run |
| 4. Embeddings | Functions committed (eb879d6); backfill script `kamu_dataset/backfill_embeddings.py` written, not run |
| 5. Screens | Done (d9dfaf4): customer filters + facility chips + demo note, owner checklist + noise level, admin "Demo" label. Typecheck, lint, tests pass in all three apps |
| 6. Search test | Script `kamu/evals/search/search_eval.py` written, not run |
| 7. All checks, Checkpoint 1 | Not started |

## Job 2: dish recogniser

Not started (Job 1 first).

## Decisions

- **Cuisines:** reuse the existing `restaurants.cuisine_type text[]`; no new `cuisines` column.
- **Facilities:** one table `facility_types` (key, label, embedding phrase, is_filter) holds the fixed list of 35 from `FAC`; a trigger rejects other keys. The 10 customer filters are the ones the dataset guide lists.
- **is_demo:** admins/SQL only (guard trigger). The 58 older `d3000000-` demo places are marked `is_demo` too, but `demo_dataset_remove.sql` deletes only the 500 new ones (by id, and only while `is_demo`). `demo_data_remove.sql` still removes the 58.
- **Embedding text:** `restaurant_embedding_text()` in SQL is the one place it's built (vibe + "Facilities: ..."). It reproduces the CSV's `facilities_text` exactly.
- **Re-embedding:** changing the vibe or facilities clears `vibe_embedding` (trigger); the apps re-embed after saving, as before.
- **Price:** dataset levels 1-4 map to `$`, `$$`, `$$$`, `$$$` (Kamu has three levels).
- **Opening hours:** converted to Kamu's `{"mon": "11:00-16:00", "sun": "Closed"}`.
- **Reviews:** `customer_id` null, like the existing demo data, instead of 200 fake accounts (code pattern beats the guide). Dates spread over the last year, fixed per review.
- **Embedding speed:** `embed-chunks` accepts `{ "batch_size": n }` (max 100, service role only) for a one-off backfill; the cron job keeps 10. Nothing to restore afterwards.
- **Search test "vibe only":** `embed-restaurant` accepts `{ "vibe_only": true }` from the service role, so the test can embed without the facilities sentence and then put it back.
- **Categories:** the dataset's 9 (Mains, Starters, Sides, Breakfast, Short Eats, Bakery, Desserts, Drinks, Sharing) are kept as is; category is free text in Kamu.

- **Search test filters:** the "with filters" run ticks only the filters a test's own rule names (a facility, area or price), listed in `FILTERS` in the script. Dish, cuisine and opening-hours rules get no filter.
- **Owner portal:** unknown facility keys are rejected by the DB trigger; the form only offers the 35 known ones. Noise level is optional.

## Problems

- `npx supabase` fails on this machine (no Windows binary in the npx install). Worked around with a local install (above).
- No `GEMINI_API_KEY` in `kamu/.env.local`: not needed for Job 1; needed for Job 2's Gemini backup and comparison.

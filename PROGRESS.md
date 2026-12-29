# Kamu autopilot progress

Plan: `docs/kamu-autopilot-guide.md`. Job 1 (`feature/demo-dataset`) is merged into `dev`. Job 2 branch: `feature/dish-recogniser` (from `dev`).

## Continue in a new session

> Read PROGRESS.md and docs/kamu-autopilot-guide.md, then continue from the next unfinished step.

Local Supabase CLI (the npm `npx supabase` package has no Windows binary on
this machine): `C:/Users/Gemini De Silva/AppData/Local/Temp/claude/s/167871014434/scratchpad/supacli/node_modules/@supabase/cli-windows-x64/bin/supabase.exe`.
If that folder is gone: `npm install supabase@3.8.0 @supabase/cli-windows-x64@3.8.0` in any folder.
Docker Desktop must be running. Start the stack from `kamu/`: `supabase.exe start`.

## Job 1: demo dataset + facilities

**Status: done on live 2026-12-29. All 6 checkpoint steps applied; merged into `dev`.**

Live after loading: 564 restaurants (558 demo), 5,742 menu items, 2,910 reviews, 27 MB (was 377 MB before the cron-history clean-up). After the backfill (read-only check): 0 of 8,628 chunks waiting; 3 restaurants have no embedding because they have no vibe text and no facilities (`d3000000-...010`, `...017`, `...057`), so they don't show in mood search. Live is 44 MB. A live mood search for "play pool" with the pool-table filter returns pool bars.

| Step | Status |
|---|---|
| 1. Check schema, RLS, triggers, seeds, search, hours | Done |
| 2. Migration + pgTAP tests | Done. All 91 pgTAP tests pass (5 files) |
| 3. Load / remove scripts | Done. 500 / 5,474 / 2,740 loaded; second run adds 0; remove script returns to the seed state |
| 4. Embeddings | Done. 506 restaurants + 8,230 chunks embedded in about 15 min; nothing waiting |
| 5. Screens | Done, and checked against local data (filters, facility chips, demo note, placeholder) |
| 6. Search test | Done. See `kamu/evals/search/README.md` |
| 7. All checks | Done. Lint, typecheck, tests and build pass in all three apps; pgTAP passes |

Search test (50 searches): hit@5 / precision@5 / MRR
- vibe only: 1.00 / 0.804 / 0.902
- vibe + facilities: 0.98 / 0.804 / 0.910 (first run 0.800 / 0.920; noise is about ±0.01)
- with filters: 0.98 / 0.852 / 0.946
- Only failure: #16 "romantic dinner for our anniversary".
- **You still need to check 15 answers by hand** (per-variant CSVs in `kamu/evals/search/results/`).

Database size: local 14 MB before, 37 MB after loading and embedding (+23 MB).
Live (read-only check): 377 MB, of which **363 MB is `cron.job_run_details`**. Fixed by the migration `20261229120200_purge_cron_history.sql` and a one-off clean-up at the checkpoint.

### Checkpoint 1 (approved and applied; `db push` was run with `--skip-vault` so live Vault secrets weren't overwritten)

1. `supabase db push`: three migrations: facilities + is_demo; search_chunks read-only; daily cron-history purge.
2. One-off: `delete from cron.job_run_details where end_time < now() - interval '7 days'`, then `vacuum full cron.job_run_details`.
3. `supabase functions deploy embed-restaurant embed-chunks mood-search ask-kamu`.
4. `supabase db query --remote=<ref> -f supabase/demo_dataset.sql`.
5. `python kamu_dataset/backfill_embeddings.py --url https://<ref>.supabase.co --service-key <service_role key> --chunks`. Needs the service-role key; asks you to type `live`.
- Undo: `demo_dataset_remove.sql`; redeploy the functions from `dev`; `facilities_and_demo_undo.sql` (tested in a rolled-back transaction).

## Job 2: dish recogniser

**Status: code written and tested; waiting for downloads (Food-101 5 GB, PyTorch GPU 2.6 GB) on a ~0.5 MB/s connection.**

Python venv: `dish_recogniser/.venv` (git-ignored). Run everything from `dish_recogniser/` with `.venv/Scripts/python`.

| Step | Status |
|---|---|
| 0. Read the repo | Done. Photos upload browser -> Storage `owners/<uid>/`; `menu_items` has name, description, price, photo_url, category (free text); no halal/veg/allergy/spice columns, so only price must never be filled. Categories: `SUGGESTED_MENU_CATEGORIES` (6). Daily limits in `_shared/owner.ts` |
| 1. Photos | Places365 val downloaded + unpacked; 600 not_food photos chosen from 30 scene types and **all checked by eye** (10 showing food/drink swapped out, replacements checked). Food-101 downloading to `data/raw/food-101.tar.gz` (resumable: `curl -C -`) |
| 2. Training | `src/train.py` written (Stage A transfer learning, Stage B fine-tuning, resumable). Not run yet |
| 3. Test | `src/evaluate.py` written (temperature, threshold on val, test once). Not run yet |
| 3b. Gemini comparison | Not started |
| 4. Service | `service/main.py` + Dockerfile + 16 tests passing (fake model) |
| 5. Connect to Kamu | Migration `20261229130000_dish_recogniser.sql` (dish_catalog 102 rows, dish_predictions, RLS); pgTAP 16/16 (all 107 pass); Edge Function `recognise-dish` + 10 Node tests; owner form fills empty fields, "AI suggestion", top 3, "Please add" price; 85 owner tests pass |
| 6. Finish | Not started |

Next, in order: unpack Food-101 -> `src/prepare_data.py` -> `pytest tests` -> `src/train.py --time-batch` -> `src/train.py` -> `src/evaluate.py` -> `src/export_onnx.py` -> Gemini comparison -> local end-to-end test -> one-command demo -> MODEL_CARD.md, DEMO_NOTES.md -> Checkpoint 3.

PyTorch GPU wheel: downloading in 32 parallel pieces (the PyTorch CDN limits each connection) with `scratchpad/pdownload.py`, checked against the official SHA-256. CPU PyTorch from PyPI is used meanwhile for smoke tests.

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

- **Batch size:** measured on the local edge runtime: about 0.12 s CPU per chunk, and the worker is killed at about 2 s. So `embed-chunks` caps the batch at 20 and the backfill uses 15. Speed comes from calling back-to-back, not from bigger batches. Nothing to restore.
- **search_chunks privileges:** an older pgTAP test expected anon to have no write privilege, but Supabase's default privileges grant it (RLS still blocked the rows). Added a revoke migration; the test answers are unchanged.
- **Cron history:** added a daily purge that keeps 7 days.
- **Dish catalogue categories:** only Kamu's six (`SUGGESTED_MENU_CATEGORIES`); starters, salads, soups-as-sides and snacks go under "Short eats". Descriptions avoid naming any ingredient not in the dish name (a test checks banned words; the ingredient rule was checked by hand).
- **Gemini reply check:** the Edge Functions validate by hand (like `menu-import/menu.ts`), not with Zod; `recognise-dish/dish.ts` keeps only name/category/description/is_food and drops marketing words and dietary claims. Code pattern beats the guide.
- **Service input:** `/predict` takes the raw photo bytes, not multipart, so nothing is spooled to a temp file on disk.
- **Daily limit:** `dish_recognise` 40 a day per owner (the model costs nothing; Gemini runs only when it is unsure).
- **not_food:** Places365 can't supply menus or empty plates (in the detail guide's list); noted as a limit.

## Problems

- Job 2 downloads are slow (~0.3-1 MB/s total). PyTorch's own CDN gives ~20-100 KB/s per connection, so the wheel is fetched in parallel pieces.

- `npx supabase` fails on this machine (no Windows binary in the npx install). Worked around with a local install (above).
- On live, the first `embed-chunks` call after a cold start hit the CPU limit (546). The backfill now retries 3 times; the run used `--batch-size 10`.
- The embed functions sometimes return a 500 or 503 on the local runtime (2 calls in 500). Re-running the backfill picks them up.
- Edge Functions weren't type-checked (no Deno on this machine). Three of them ran against real data; `ask-kamu` loads but needs a Gemini key to test its facility filter.
- The customer home page lists every restaurant with no limit (about 564 on live after loading). It works, but the page gets long and slow. Not fixed, because the guide doesn't ask for it.
- The live service-role key was pasted into the chat in an error message. Consider rotating it after the demo (this also changes the anon key in all three apps' `.env.local`).
- No `GEMINI_API_KEY` in `kamu/.env.local`: not needed for Job 1; needed for Job 2's Gemini backup and comparison.

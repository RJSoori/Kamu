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

**Status: done on `feature/dish-recogniser`, all checks pass. Waiting at Checkpoint 3 (merge into `main`). Nothing pushed; live Supabase not changed for Job 2.**

Demo: `python demo.py` (needs Docker; `SUPABASE_CLI` set to the path above). Demo photos (git-ignored): `dish_recogniser/data/demo_photos/`. Notes: `docs/DEMO_NOTES.md`.

Python venv: `dish_recogniser/.venv` (git-ignored, PyTorch 2.14.1+cu126). Run from `dish_recogniser/` with `.venv/Scripts/python`.
Data (git-ignored): `data/raw/food-101/` (unpacked, MD5 checked), `data/raw/places365/`, `data/prepared/`, `data/manifest.csv`.
Model files (git-ignored): `models/dish_model.onnx`, `models/model_meta.json`, `models/stage_*_best.pt`, `models/test_logits.npz`; the 200-photo run is kept in `models/run_200/`.

| Step | Status |
|---|---|
| 0. Read the repo | Done |
| 1. Photos | Done. 50,805 train / 5,130 val / 25,340 test; 600 not_food checked by eye; no-overlap test passes |
| 2. Training | Done. 500 photos per dish; Stage B (fine-tuning) chosen, val macro F1 0.754 (Stage A 0.661; 200-photo run 0.685) |
| 3. Test (once) | Done. Top-1 80.0%, top-3 92.0%, macro F1 0.801, 73.8% accepted at 92.5% correct; not_food 95.6%. `reports/test_results.md` |
| 3b. Gemini comparison | Done. 100 photos: ours 83% / macro F1 0.782, Gemini 96% / 0.950; both together 93% with Gemini for 25 photos. Median 112 ms vs 2.93 s; $0 vs $0.50 per 1,000. `reports/gemini_comparison.md` |
| ONNX | Done. Same top-1 as PyTorch on 200/200; 16.5 MB |
| 4. Service | Done. 22 tests pass (incl. real model) |
| 5. Connect to Kamu | Done. All five paths work on local Supabase (`reports/e2e_local.md`) |
| 6. Finish | Done. MODEL_CARD.md, DEMO_NOTES.md; `python demo.py` run for real: model, not-food and Gemini paths all worked through it |
| Checks | Done. pytest 22, pgTAP 107, dish Node tests 10, vitest 32 + 85 + 35; lint, typecheck and build pass in all three apps |

### Hosting suggestion for the model (Checkpoint 2, not created)

Measured: model 16.5 MB, service ~94 MB memory, ~6 s cold start (laptop). Cheapest: **Azure App Service F1 (Free), Linux, Python code deploy: $0** (1 GB RAM, 60 CPU minutes a day, about 30,000 photos at 0.11 s; no SLA, sleeps when idle, so the first photo after a quiet spell may take longer than the 5 s limit and go to Gemini). If that is too slow: **B1 Basic, about $13/month** (third-party figure; confirm in Azure's calculator). Until approved, live uses Gemini only (`DISH_SERVICE_URL` unset).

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
- **Menu sections (asked by the owner):** a database trigger saves "Main dishes", "Main course" and similar as "Mains", so imported menu cards and the dish recogniser share one section. Migration `20261229140000_menu_category_mains.sql`; applied locally only. Live needs Checkpoint 1.
- **not_food:** Places365 can't supply menus or empty plates (in the detail guide's list); noted as a limit.

## Problems

- Training first hung: 6+6 photo-loading helpers on Windows each reserve ~1.3 GB of virtual memory, plus Docker's 7.5 GB, ran out. Now 4+2, and local Supabase was stopped while training.
- Food-101 lists `cheesecake` before `cheese_plate`; the config now follows the dataset's order.
- `demo.py`: the plain `supabase start` runtime doesn't read `functions/.env.local`, so the demo now starts `functions serve --env-file` itself.
- Stopping the dev servers by force can leave `kamu_restaurants/.next/dev/types/routes.d.ts` half-written, which breaks `tsc`/`build`. Fix: delete `.next/dev` (it is regenerated).
- Job 2 downloads are slow (~0.3-1 MB/s total). PyTorch's own CDN gives ~20-100 KB/s per connection, so the wheel is fetched in parallel pieces.

- `npx supabase` fails on this machine (no Windows binary in the npx install). Worked around with a local install (above).
- On live, the first `embed-chunks` call after a cold start hit the CPU limit (546). The backfill now retries 3 times; the run used `--batch-size 10`.
- The embed functions sometimes return a 500 or 503 on the local runtime (2 calls in 500). Re-running the backfill picks them up.
- Edge Functions weren't type-checked (no Deno on this machine). Three of them ran against real data; `ask-kamu` loads but needs a Gemini key to test its facility filter.
- The customer home page lists every restaurant with no limit (about 564 on live after loading). It works, but the page gets long and slow. Not fixed, because the guide doesn't ask for it.
- The live service-role key was pasted into the chat in an error message. Consider rotating it after the demo (this also changes the anon key in all three apps' `.env.local`).
- No `GEMINI_API_KEY` in `kamu/.env.local`: not needed for Job 1; needed for Job 2's Gemini backup and comparison.

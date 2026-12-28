# Kamu Integration Guide: Demo Dataset + Dish Photo Recogniser

For Claude Code. This is the main guide. It sets the order of work and how the two parts fit together. Two other files hold the details:

- **Dataset:** `kamu_dataset/GUIDE_FOR_CLAUDE_CODE.md`
- **Recogniser:** `docs/kamu-dish-recogniser-guide.md`

If the files disagree, follow this one. If any of them disagrees with the real code, stop and tell me.

## 1. What we are adding

1. **Dataset:** 500 fictional restaurants, 5,474 menu items, 2,740 reviews and 50 test searches. The data is ready.
2. **Facilities:** Wi-Fi, reading corner, pool table and so on, stored, searchable and filterable.
3. **Dish photo recogniser:** an owner uploads a dish photo and Kamu suggests the name, category and description. Our own fine-tuned model comes first, and Gemini is the backup. **This model is not trained yet.**

## 2. Rules

1. Do one stage at a time. At the end of each stage, show me what changed, the test results and any problems. Then **stop and wait for my approval**.
2. Start from `dev`. Use one branch per part: `feature/demo-dataset`, then `feature/dish-recogniser`.
3. Test on a local Supabase first. Do not run migrations, load data, deploy functions, push, or create cloud services without asking me.
4. Never edit an old migration. Add a new one.
5. Every new table needs RLS and a pgTAP test. Keep the service-role key inside Edge Functions only.
6. Reuse what exists: seed scripts, the menu import function, shared helpers, Zod schemas and usage limits.
7. Do not commit photos, model files, secrets or Food-101 to Git.
8. Do not add any new agents.
9. Never invent results. Every number must come from a script I can run again.
10. Explain each stage in simple words, because I have to explain it in an interview.

## 3. Where the files go

```
(repo root)
  docs/kamu-integration-guide.md
  docs/kamu-dish-recogniser-guide.md
  kamu_dataset/                  from Kamu_dataset.zip
  dish_recogniser/               new: training code and FastAPI service
  kamu/supabase/migrations/      new migrations
  kamu/supabase/functions/recognise-dish/     new Edge Function
  kamu/evals/search/             new search quality test
```

Check that this fits the repo. If a better place exists, suggest it.

## 4. How the two parts connect

| Shared item | Used by the dataset | Used by the recogniser | Rule |
|---|---|---|---|
| **Categories** | Each menu item has one | Suggests one | One shared list. Compare the dataset's list with Kamu's and make one mapping |
| **Food-101 class** | `food101_class` in `menu_items.csv` covers 53 of the 101 classes | Model output | Use it only to help draft `dish_catalog`. No need to store it in `menu_items` |
| **`dish_catalog`** | `dishes.py` has names and descriptions to start from | Fills the form when our model is confident | One row per model class. Several dishes can share a class, so descriptions must be general |
| **Menu items** | Loads them | Fills in a new one | Both must pass the same checks, and both must update `search_chunks` through the existing trigger |

Dataset categories: Mains, Starters, Sides, Breakfast, Short Eats, Bakery, Desserts, Drinks, Sharing.

The dataset has **no photos**. Leave photos empty. Do not use Food-101 images as restaurant photos.

---

## PART A: DATASET

### Stage 1: Check the repo (change nothing)
- Read the migrations, RLS policies, triggers, seed and remove scripts, search code, embedding functions, menu import and the photo upload flow.
- Report:
  - each CSV column and its matching database column, or "missing"
  - how demo rows are marked and removed now
  - the real shape of `opening_hours`
  - how demo customers are created
  - category differences
  - which migrations and functions are live, using read-only list commands
- Suggest the migration for Stage 2.

### Stage 2: Database changes
Likely columns on `restaurants`, but use existing ones where they do the job:

| Column | Purpose |
|---|---|
| `facilities text[]` | Filters and search |
| `cuisines text[]` | More than one cuisine per place |
| `noise_level text` | quiet, moderate, lively or loud |
| `is_demo boolean` | Safe removal |

- Limit facilities to a fixed list, taken from `FAC` in `types_data.py`.
- Owners can edit facilities, cuisines and noise level on their own listings. They must not be able to change `is_demo`. Extend the guard trigger.
- Changing `facilities` must refresh the restaurant's embedding.
- **Done when:** migrations run from zero, old tests pass, and new pgTAP tests pass.

### Stage 3: Load the data
- Extend the existing load script: restaurants, then menu items, then reviews. Use the UUIDs given and upserts, in batches.
- Remove the old 58 demo restaurants only if I say so.
- Extend the remove script to delete demo rows only.
- **Done when:** loading once gives 500, 5,474 and 2,740 new rows, loading twice adds nothing, and removing leaves every other row untouched.

### Stage 4: Embeddings
- Embed `vibe_description` plus a sentence listing the facilities. Build that sentence in one shared function, so real restaurants get it too.
- Loading creates about 8,200 chunks. At 10 a minute this takes about 14 hours. Suggest a safe temporary batch size after measuring one batch, and put it back afterwards.
- Check the database size before and after. The free plan allows 500 MB.
- **Done when:** nothing is waiting and no restaurant is missing an embedding.

### Stage 5: Screens
- **Customer site:** facility filters kept in the URL, and facilities shown on the restaurant page.
- **Owner portal:** a facilities checklist on the listing form.
- **Admin portal:** a "Demo" label on demo listings.
- **Customer site:** a clear "Demo data" note while demo restaurants are shown.
- If a user asks Ask Kamu for a pool table, its search tool should use the facility filter. This changes an existing tool, not a new agent.

### Stage 6: Measure search quality
- Write a Python and Pandas script that runs the 50 searches in `search_tests.csv` through Kamu's real search.
- Report hit@5, precision@5 and MRR for three versions: vibe only, vibe plus facilities, and vibe plus facilities with filters.
- Save a CSV, one chart and a list of failed searches.
- Do not call Gemini here, so the test is free to repeat.
- I will check at least 15 answers by hand before we trust the scores.

**Part A is finished here. Merge it into `dev` before starting Part B.**

---

## PART B: DISH PHOTO RECOGNISER

### Stage 7: Train and test the model
Follow Phases 1 to 4 in the recogniser guide. In short:
- EfficientNet-B0 with ImageNet weights, first transfer learning, then fine-tuning
- All 101 Food-101 dishes plus `not_food`. Local dishes are optional in version 2
- Training runs in Google Colab, and **I run the notebook**
- Report top-1, top-3, macro F1, and a comparison with Gemini
- **Done when:** the tested model is exported to ONNX and `MODEL_CARD.md` is written

While I collect photos and train, you may build Stages 8 to 10 with a **fake service** that returns fixed answers. Mark it clearly as fake, and make sure it can't be switched on in production.

### Stage 8: FastAPI service
Follow Phase 5 of the recogniser guide: `GET /health` and `POST /predict`, a shared secret, file checks, no saved photos.

### Stage 9: Edge Function `recognise-dish`

```
check login -> check the owner can edit this restaurant -> check daily limit
  -> call our model (5 second timeout)
       confident dish      -> read dish_catalog -> suggestion
       confident not_food  -> warning, owner can continue
       unsure or failed    -> Gemini -> Zod check -> suggestion
       Gemini fails too    -> empty form
```

Return the same shape every time:

```json
{
  "status": "suggested | unsure | not_food | unavailable",
  "source": "model | gemini | none",
  "name": "Fried Rice",
  "category": "Mains",
  "description": "Rice stir-fried with vegetables and seasoning.",
  "alternatives": ["Paella", "Bibimbap", "Risotto"],
  "confidence": 0.94
}
```

- `confidence` is our model's score. Use `null` for Gemini.
- Never return price, halal, vegetarian, allergy, spice or portion information, even if Gemini sends it.
- Add the `dish_catalog` table, one row per class. Draft the text, then **I check every row**.
- Add a prediction log table: source, suggested name, final name, confidence, model version and time taken. No photo, and RLS on.
- **Done when:** tests cover every path above, plus a wrong owner, a daily limit reached, and both services down.

### Stage 10: Owner screen
- Upload, loading state, then fill **empty** fields only. Never replace what the owner typed.
- Label suggestions "AI suggestion" and leave price as "Please add".
- When unsure, show the alternatives as buttons.
- If recognition fails, saving a dish must still work as it does today.
- After saving, check that the new dish gets a search chunk and can be found.

---

## PART C: FINISH

### Stage 11: Test everything together
Run this path from start to finish:
1. An owner uploads a dish photo and gets a suggestion.
2. The owner adds a price and saves.
3. The dish is embedded.
4. A customer finds it by search.
5. A customer filters by "reading corner" and sees only matching places.
6. Stop the model service and upload again. Gemini takes over.
7. Stop both. The empty form still works.

Then run all lint, type, unit, pgTAP and build checks for the three apps.

### Stage 12: Release
Prepare a checklist for me and wait at each step:
1. Back up the live database.
2. Run the migrations.
3. Deploy the Edge Functions and set secrets.
4. Load the demo data, then wait for the embeddings.
5. Host the model service. Tell me the cost first.
6. Merge `dev` into `main` to deploy the apps.
7. Repeat the Stage 11 path on the live site.

Write down how to undo each step.

## 5. My jobs

- [ ] Copy the files into the repo as shown in section 3
- [ ] Take 150-200 `not_food` photos
- [ ] Run the Colab training
- [ ] Check the `dish_catalog` text
- [ ] Check 15 search answers and the Singlish reviews
- [ ] Approve each stage

## 6. If time is short

Keep this order and stop where needed:
1. Stages 1 to 4: data and embeddings
2. Stage 6: search quality results
3. Stage 5: facility filters on the customer site only
4. Stages 7 to 10: the recogniser

If the model isn't ready, release `recognise-dish` with Gemini only. Do not call it a trained model in the demo until it is one. If hosting the model fails, run it on my laptop with a local Supabase for the demo.

## 7. First message to give Claude Code

> Read docs/kamu-integration-guide.md, then kamu_dataset/GUIDE_FOR_CLAUDE_CODE.md and docs/kamu-dish-recogniser-guide.md. Do Stage 1 only. Don't change any files. Give me the column mapping, anything in the guides that doesn't match the code, and your suggested migration for Stage 2. Then stop.

For every later stage:

> Stage [number] is approved. Do Stage [next number] only, then show me the results and stop.

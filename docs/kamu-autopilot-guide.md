# Kamu Autopilot Guide for Claude Code

The project owner has very little time. Do as much as possible without asking. Only stop at the **three checkpoints** below, or if something is truly blocked.

**Job 1:** load 500 demo restaurants into Kamu and make facilities searchable.
**Job 2:** train a dish photo recogniser and connect it to the owner portal, with Gemini as backup.

Finish Job 1 before starting Job 2.

## 1. Which guide to follow

This file comes first. Use these for details:
- `docs/kamu-integration-guide.md`
- `docs/kamu-dish-recogniser-guide.md`
- `kamu_dataset/GUIDE_FOR_CLAUDE_CODE.md`

This file **replaces** these parts of the others:

| Other guides say | Do this instead |
|---|---|
| Stop after every stage | Stop only at the three checkpoints |
| Owner takes `not_food` photos | Use public photos (section 5, step 1) |
| Owner runs Google Colab | Train on this computer (section 5, step 2) |
| Owner checks every catalogue row | Check them yourself with the rules in section 5, step 5, then list any you doubt |
| Add local dishes | Skip. Version 1 is 101 dishes plus `not_food` |
| Compare with Gemini on 300 photos | Use 100, so the free quota lasts |

## 2. Checkpoints (stop and ask)

1. **Before changing the live Supabase project:** migrations, loading data, or deploying functions.
2. **Before anything that costs money or creates a cloud service.**
3. **Before merging into `main`.**

At each one, give a short summary, the exact commands, how to undo them, and one yes/no question.

Also stop if you need a password, key or login, or if work already in the repo would be lost.

## 3. How to work

- Read the repo before changing anything. If the guides don't match the code, follow the code's own patterns and write down what you chose.
- Work on branches from `dev`: `feature/demo-dataset`, then `feature/dish-recogniser`. Commit after each finished step.
- Test on a local Supabase. If Docker isn't available, say so at once and suggest the simplest safe option. Do not test on the live project.
- Keep `PROGRESS.md` updated with: done, next, decisions, problems, and the command to continue. If the session ends, a new one must be able to carry on from it.
- Run long tasks in the background, save checkpoints, and make them resumable. Continue with other work while they run.
- Fix failing tests yourself. After three failed tries at the same problem, write it down, move on if possible, and report it.
- Never commit secrets, photos or large model files.
- Never invent results, skip a failing test, or change test answers to improve a score.
- Do not add new agents or extra features.

## 4. Job 1: Dataset

1. **Check** the schema, RLS, triggers, seed scripts, search code and `opening_hours` format.
2. **Migration:** add `facilities`, `cuisines`, `noise_level` and `is_demo` to `restaurants`, unless they already exist. Owners can edit the first three, but not `is_demo`. Add pgTAP tests.
3. **Load script:** restaurants, menu items, then reviews. It must be safe to run twice. The remove script must delete demo rows only.
4. **Embeddings:** use the vibe text plus a sentence listing the facilities. The normal queue would take about 14 hours, so use a larger temporary batch, then restore the old setting.
5. **Screens:** facility filters and facility labels on the customer site, a facilities checklist in the owner portal, and a small "Demo data" note. Show a neutral placeholder where there is no photo.
6. **Search test:** run the 50 searches in `search_tests.csv` and save hit@5, precision@5 and MRR for vibe only, vibe plus facilities, and with filters.
7. Run all checks, then stop at **Checkpoint 1**.

**Done when:** loading gives 500 restaurants, 5,474 menu items and 2,740 reviews, running it again adds nothing, every restaurant has an embedding, and searching "pool table" returns places with a pool table.

## 5. Job 2: Photo recogniser

### Step 1: Photos
- **Food:** `torchvision.datasets.Food101`, about 5 GB. Check there is at least 15 GB of free disk space first.
- **Not food:** `torchvision.datasets.Places365` with `split="val", small=True`. Pick about 600 photos of rooms, streets, offices, shops and buildings. Leave out scenes likely to show food, such as bakeries, markets, food courts, kitchens and dining rooms. Look through a sample and remove any that show food.
- Split: Food-101 official test photos are for testing only. Take validation photos from its training part. Split the not-food photos 70/15/15.
- Record where the data came from and its terms in `MODEL_CARD.md`. Do not publish the photos or use them in Kamu.

### Step 2: Training
Check the hardware, time one small batch, and work out how long each option will take. Then choose:

| Computer | Plan |
|---|---|
| NVIDIA GPU | 200 photos per dish, train the last layer, then fine-tune the last blocks. Increase to 500 if time allows |
| No GPU | 100 photos per dish. Run the frozen EfficientNet-B0 once, save the features, and train the last layer on them. Then fine-tune only the last block for a few epochs, in the background |

- Keep the last-layer result as the baseline. Use the fine-tuned version only if it is better on validation photos.
- If fine-tuning would take more than 12 hours, reduce the photos or epochs, and write down the change. If it still doesn't fit, prepare a one-click Colab notebook as plan B and tell the owner.
- If only the last layer was trained, call it **transfer learning**, not fine-tuning, in every report.

### Step 3: Test
- Choose the confidence limit on validation photos. Aim for at least 90% correct among accepted answers.
- Run the test set once. Report top-1, top-3, macro F1, the share of photos accepted, `not_food` results and the 20 most common mix-ups.
- On CPU, a balanced test sample of 50 photos per dish is acceptable. State the number used.
- Compare with Gemini on 100 of the same photos. Use a fixed model version, slow the calls down and save the replies.
- Export to ONNX and check it gives the same answers as PyTorch.

### Step 4: Service
FastAPI with `GET /health` and `POST /predict`, a shared secret, file type and size checks, and no saved photos. Add a Dockerfile and tests.

### Step 5: Connect to Kamu
- Add the Edge Function `recognise-dish`:

```
check login, ownership and daily limit
  -> our model
       sure              -> name, category, description from dish_catalog
       not food          -> warning only
       unsure or down    -> Gemini -> check with Zod
       Gemini also fails -> normal empty form
```

- Write `dish_catalog`: one row per class with name, category and one general sentence. Use only Kamu's categories. Do not name a meat or ingredient unless it is part of the dish name, and avoid words like "delicious" or "fresh".
- Never fill in price, halal, vegetarian, allergy, spice or portion details. Remove them on the server even if Gemini returns them.
- Log each prediction without the photo. Turn on RLS.
- In the owner portal, fill empty fields only, label them "AI suggestion", show the top 3 names when unsure, and save only when the owner presses Save.

### Step 6: Finish
- Test: a food photo, a not-food photo, an unsure photo, the model service stopped, and both services stopped.
- Default for the demo: Kamu, local Supabase and the model service all running on this computer, started with **one command**.
- For the live site, use Gemini only until the owner approves hosting for the model at **Checkpoint 2**. Suggest the cheapest suitable option with its cost.
- Run all checks, then stop at **Checkpoint 3**.

## 6. Final report

Write `docs/DEMO_NOTES.md`, at most two pages, in simple English:
1. What was built
2. Real results: search scores, model accuracy, comparison with Gemini
3. How the model works, explained for a beginner: EfficientNet-B0, transfer learning, fine-tuning, confidence, top-3 and F1
4. A 5-minute demo script, using real photos
5. Ten likely interview questions with short answers
6. Limits: demo restaurants are fictional, and the model knows no Sri Lankan dishes yet
7. What is not finished

## 7. Start message

> Read docs/kamu-autopilot-guide.md and follow it. The other guides are for details only. Start with Job 1 now and keep going without asking me, except at the three checkpoints or if you are truly blocked. Keep PROGRESS.md updated. First, tell me in five lines or fewer if anything is missing on this computer, such as Docker, Python, disk space or keys, then begin.

To continue in a new session:

> Read PROGRESS.md and docs/kamu-autopilot-guide.md, then continue from the next unfinished step.

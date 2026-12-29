# Model card: Kamu dish recogniser 1.0.0

## What it does

It looks at one photo a restaurant owner uploads for a menu item. It returns the most likely of 102 classes (101 dishes plus `not_food`), a calibrated confidence and the top 3. The owner portal uses this only to pre-fill empty fields (name, category, description), marked "AI suggestion". The owner always checks the fields and saves them. The model never suggests a price, halal, vegetarian or vegan status, allergens, spice level or portion size.

When the confidence is under the limit (0.58), the result counts as **unsure**. Gemini is then asked instead, and the owner also gets the model's top 3 names as buttons.

## Model

| | |
|---|---|
| Architecture | EfficientNet-B0 from torchvision, ImageNet weights (`IMAGENET1K_V1`) |
| Input | 224 x 224 RGB: short side resized to 256, centre crop, ImageNet normalisation (`src/preprocess.py`, shared by training, testing and the service) |
| Training | Stage A, **transfer learning**: the pretrained layers are frozen and only a new last layer is trained (lr 1e-3, 12 epochs, early stopping). Stage B, **fine-tuning**: the last layer plus the last 3 feature blocks are trained, with BatchNorm kept in eval mode (lr 1e-4, 12 epochs). AdamW, mixed precision, class-weighted loss, seed 42 |
| Augmentation (training photos only) | random resized crop (50-100%), horizontal flip, rotation up to 10 degrees, light colour changes |
| Chosen | Stage B, the better one on validation photos (macro F1 0.754, against 0.661 for Stage A) |
| Calibration | temperature scaling on validation photos, T = 1.382 (calibration error 0.064 before, 0.022 after) |
| Confidence limit | 0.58: the lowest where accepted validation answers are at least 90% correct |
| Format in production | ONNX (opset 17), 16.5 MB, ONNX Runtime on CPU. It gives the same top-1 answer as PyTorch on 200 of 200 test photos (largest probability difference 5e-6) |
| Hardware | trained on an NVIDIA RTX 2050 laptop GPU (4 GB), about 95 minutes |

## Data

| Split | Food-101 dishes | not_food | Total |
|---|---|---|---|
| Train | 495-500 per dish | 419 | 50,805 |
| Validation | 49-50 per dish | 90 | 5,130 |
| Test | 250 per dish (Food-101's official test set) | 90 | 25,340 |

- **Food-101** (Bossard, Guillaumin and Van Gool, ETH Zurich, 2014), via `http://data.vision.ee.ethz.ch/cvl/food-101.tar.gz`, MD5 checked. 101 dishes, 1,000 photos each. Validation photos come from its training part. Its official test photos are used only for the one final test.
- **not_food**: 600 photos from the Places365 "small" validation set (Zhou et al., MIT). They come from 30 scene types: rooms, streets, offices, shops and buildings. Scenes likely to show food (bakeries, markets, kitchens, dining rooms, restaurants) were left out. All 600 were checked by eye on contact sheets, and 10 showing food or drink were replaced, with the replacements checked too. These are split 70/15/15 within each scene type.
- **Cleaning**: EXIF rotation applied, EXIF removed, RGB, short side 256. No broken files. Exact copies (SHA-256) and near copies (dHash, Hamming distance 3 or less) that crossed splits were dropped from train and validation, never from test: 115 photos. `tests/test_splits.py` proves no file, identical photo or near copy is in two splits.
- **Terms**: Food-101's photos come from Foodspotting and belong to their photographers: "any use beyond scientific fair use must be negotiated with the respective picture owners". Places365 is for non-commercial research and education. The photos are used here only to train and test the model. They are not in Git and never shown in Kamu. **Check these terms before any commercial launch.**

## Results (test set, run once, `reports/test_results.md`)

| Group | Photos | Top-1 | Top-3 | Macro F1 | Accepted | Correct when accepted |
|---|---|---|---|---|---|---|
| All classes | 25,340 | 80.0% | 92.0% | 0.801 | 73.8% | 92.5% |
| Food-101 dishes | 25,250 | 79.9% | 92.0% | 0.799 | 73.7% | 92.4% |

- **not_food** (90 photos): 95.6% recognised (F1 0.977), 92.2% accepted. 0.0% of food photos were called not_food.
- **Test vs validation**: test top-1 (80.0%) is higher than validation top-1 (75.6%). Food-101's training part, where validation photos come from, has some deliberately uncleaned, wrongly labelled photos; its test photos were cleaned by hand. So the validation score is the more cautious one.
- **Weakest dishes** (F1): steak 0.48, filet mignon 0.55, pork chop 0.58, apple pie 0.59, foie gras 0.59. **Most common mix-up**: filet mignon taken for steak (66 of 250). Nearly all of the top 20 mix-ups are dishes that look alike: cuts of beef, chocolate cake and mousse, gnocchi and ravioli, dumplings and gyoza.
- **20 wrong answers** (`reports/wrong_predictions.csv`): 12 of the 20 were marked unsure, so Gemini would have been asked. Several confident mistakes are look-alikes (bread pudding and French toast). A few photos look mislabelled in the dataset itself.
- **Effect of more data** (`reports/run_comparison.md`): with 200 training photos per dish, validation macro F1 was 0.685; with 500 it was 0.754.

## Our model vs Gemini

Same 100 test photos, one each from 100 classes. Gemini: `gemini-3.5-flash-lite`, a fixed version, temperature 0, the same class list plus "unsure" (`reports/gemini_comparison.md`).

| | Our model | Gemini |
|---|---|---|
| Top-1 accuracy | 83% | **96%** |
| Macro F1 | 0.782 | **0.950** |
| Unsure | 25% | 1% |
| Correct when it answered | 94.7% | 97.0% |
| Median / p95 time per photo | **112 / 145 ms** (laptop CPU) | 2.9 / 7.0 s (over the internet) |
| Cost per 1,000 photos | **$0** to run (hosting is separate) | $0.50 at paid prices ($0 on the free tier, within its quota) |

**Gemini is more accurate on its own.** As Kamu uses them, with our model when sure and Gemini only when unsure, 93 of 100 are right and Gemini is needed for only 25 of 100 photos. That keeps most uploads fast, free and inside the free quota. Food-101 has been public since 2014, so Gemini may have seen these photos in its training; our model never saw the test photos. With 100 photos, one photo is one percentage point.

## Limits

- **Dishes it knows**: only Food-101's 101 international dishes. Sri Lankan dishes such as kottu, hoppers, string hoppers and rice and curry are not classes. On those it will be unsure, or wrong with some confidence, and Gemini answers instead. Version 2 can add local dishes once there are about 100 photos of each from several places. It was not possible to check whether `rice_and_curry` gets mixed up with `chicken_curry`, because there are no rice and curry photos yet.
- **Not tested on dishes it never saw**: no such labelled photos were available.
- **not_food** has seen rooms, streets, offices, shops and buildings, but not menus, empty plates, drinks or people, which owners might also upload.
- **Photo style**: Food-101 photos are mostly phone photos of restaurant plates from US and European diners, 2014. Kamu photos, such as Sri Lankan dishes, banana leaves and different lighting, may score lower.
- **One dish per photo.** It does not find ingredients, calories or allergens, and must never be used for safety information.

## Owner-facing safety

- Suggestions only fill empty fields, are labelled, and are saved only when the owner presses Save.
- The model's suggestion text comes from `dish_catalog`. Those descriptions are general, name no ingredient that isn't in the dish name, and avoid "delicious", "fresh" and "homemade". A test checks the banned words; the ingredient rule was checked by hand. The owner should still review them before release.
- Gemini's reply is cleaned on the server. Only name, category and description are kept, and dietary or marketing words drop the field.
- No photo is stored by the model service or in the prediction log.

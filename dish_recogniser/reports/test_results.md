# Test results

Made once by `src/evaluate.py` on the official Food-101 test photos plus held-out not_food photos. Model 1.0.0: EfficientNet-B0, fine-tuning (Stage B), 500 training photos per dish.

## Chosen on validation photos

- Temperature: 1.382 (calibration error on validation: 0.064 before, 0.022 after)
- Confidence limit: 0.58, the lowest where accepted validation answers are at least 90% correct (validation: 69.2% accepted, 90.3% correct)

## Test set

| Group | Photos | Top-1 | Top-3 | Macro F1 | Accepted | Correct when accepted |
|---|---|---|---|---|---|---|
| All classes | 25340 | 80.0% | 92.0% | 0.801 | 73.8% | 92.5% |
| Food-101 dishes | 25250 | 79.9% | 92.0% | 0.799 | 73.7% | 92.4% |

not_food (90 photos): 95.6% recognised as not_food, 92.2% accepted. Food photos wrongly called not_food: 0.0%.

Test-set calibration error: 0.034.

## 20 most common mix-ups

| True | Predicted | Count |
|---|---|---|
| filet_mignon | steak | 66 |
| steak | prime_rib | 33 |
| chocolate_mousse | chocolate_cake | 24 |
| tuna_tartare | beef_tartare | 24 |
| gnocchi | ravioli | 22 |
| steak | pork_chop | 22 |
| steak | filet_mignon | 22 |
| bread_pudding | apple_pie | 21 |
| chocolate_cake | chocolate_mousse | 21 |
| hamburger | pulled_pork_sandwich | 20 |
| lobster_bisque | clam_chowder | 20 |
| apple_pie | bread_pudding | 19 |
| filet_mignon | prime_rib | 19 |
| pork_chop | steak | 19 |
| prime_rib | steak | 19 |
| spring_rolls | samosa | 18 |
| apple_pie | baklava | 17 |
| dumplings | gyoza | 17 |
| onion_rings | fried_calamari | 17 |
| cheesecake | strawberry_shortcake | 16 |

## Weakest 10 classes (F1)

| Class | F1 |
|---|---|
| steak | 0.482 |
| filet_mignon | 0.548 |
| pork_chop | 0.578 |
| apple_pie | 0.591 |
| foie_gras | 0.591 |
| bread_pudding | 0.599 |
| ravioli | 0.631 |
| chocolate_mousse | 0.641 |
| scallops | 0.650 |
| tuna_tartare | 0.658 |

Per-class F1: `per_class_f1.csv`. 20 wrong answers to look at: `wrong_predictions.csv`.

Not tested: dishes the model was never trained on (no such photos are available yet).

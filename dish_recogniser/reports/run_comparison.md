# 200 vs 500 training photos per dish (validation set)

Same validation photos (5,130), same settings, only `train_per_class` changed.
Numbers are from `run_200/stage_comparison.md` and `stage_comparison.md`.

| Training photos per dish | Stage A (last layer) | Stage B (fine-tuning) | Training time on the RTX 2050 |
|---|---|---|---|
| 200 | 0.632 | 0.685 | about 30 min |
| 500 | 0.661 | **0.754** | about 95 min |

Best validation macro F1. The 500-photo Stage B model is the one used. With 200 photos, Stage B's
training loss kept falling while validation stopped improving (it was starting to memorise);
more photos fixed most of that.

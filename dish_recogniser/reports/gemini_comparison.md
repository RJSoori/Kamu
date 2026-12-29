# Our model vs Gemini

Made by `src/compare_gemini.py`: the same 100 test photos (one each from 100 of the 102 classes, seeded). Gemini model: `gemini-3.5-flash-lite` (reported version: gemini-3.5-flash-lite), temperature 0, the class list plus "unsure", 7 s between calls. Our model: 1.0.0, confidence limit 0.58; its time is ONNX Runtime on this laptop's CPU, Gemini's is the full round trip over this internet connection.

| | Our model | Gemini |
|---|---|---|
| Top-1 accuracy (ours: its best guess, even when unsure; Gemini: "unsure" counts as wrong) | 83.0% | 96.0% |
| Macro F1 (over the 100 true classes) | 0.782 | 0.950 |
| Said unsure / not accepted | 25.0% | 1.0% |
| Correct when it gave an answer | 94.7% | 97.0% |
| Failed calls | 0 | 0 |
| Median time per photo | 109 ms | 2.93 s |
| p95 time per photo | 139 ms | 7.01 s |
| Cost per 1,000 photos | $0 to run (hosting is separate) | $0.503 at paid prices (free tier: $0 within quota) |

Gemini tokens per photo: 1565 in, 13 out on average. Prices used: $0.3/1M input, $2.5/1M output (ai.google.dev/gemini-api/docs/pricing, standard paid tier, checked 2026-12-29).

**As Kamu uses them** (our model when it is sure, Gemini only when it is unsure): 93 of 100 correct, with Gemini called for 25 of 100 photos. Gemini got 22 of those 25 right.

Gemini is the more accurate on its own. Food-101 has been public since 2014, so Gemini may have seen these photos during its training; our model has never seen the test photos.

With 100 photos, one photo is one percentage point, so small differences are noise.
Every reply: `gemini_replies/` (not in Git). Per photo: `gemini_comparison.csv`.

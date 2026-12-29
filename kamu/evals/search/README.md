# Search-quality test

`search_eval.py` runs the 50 searches in `kamu_dataset/output/search_tests.csv`
through the real `mood-search` Edge Function and scores the top results
against the dataset's list of correct restaurants. No Gemini, so it's free to
repeat. How to run it, the metrics and the filter rules are in the script's
header.

## Results (local Supabase, 2026-12-29, 500 demo + 6 seed restaurants)

| Variant | hit@5 | precision@5 | MRR |
|---|---|---|---|
| Vibe only | 1.00 | 0.804 | 0.902 |
| Vibe + facilities | 0.98 | 0.804 (first run 0.800) | 0.910 (first run 0.920) |
| Vibe + facilities + filters | 0.98 | 0.852 | 0.946 |

Files: `results/summary.csv`, one CSV per variant (every search, its scores
and its top 5 marked ✓/✗), `results/search_quality.png`,
`results/failed_searches.md`.

## What it means

- **Run-to-run noise is about ±0.01.** Running "vibe + facilities" twice gave
  slightly different scores, from near-ties swapping places after the
  embeddings were recomputed. Differences smaller than that aren't real.
- **The facilities sentence makes no measurable difference here.** The
  dataset's vibe descriptions already mention most facilities in prose ("a
  friendly pub with a pool table"), so vibe-only search finds them too. The
  sentence still matters for real listings, where an owner ticks a box but
  doesn't write it into the description. This test can't show that.
- **Filters help:** precision@5 rises from 0.80 to 0.85 and MRR from 0.91 to
  0.95. Of the 22 searches with a filter, 6 improve (biggest: #50, the
  Singlish pool-table search, 0.2 → 1.0 precision) and the rest were already
  perfect. One unfiltered search (#23) moved, and that was noise.
- **The one failed search** is #16 "romantic dinner for our anniversary"
  (correct answer: French or fine dining). Search returns trattorias and beach
  grills. "Romantic" in the vibe texts isn't tied to fine dining.
- **The weakest after that:** #14 "smoothie bowl near the beach" (0.2) and #22
  "cheese kottu in Nugegoda" (2 correct places, so 0.4 is its maximum).

Before trusting the scores, check at least 15 of the ✓/✗ marks in the
per-variant CSVs by hand.

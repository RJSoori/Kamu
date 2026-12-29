# Stage A vs Stage B (validation set)

| Stage | What was trained | Best val macro F1 |
|---|---|---|
| A: transfer learning | last layer only | 0.6316 |
| B: fine-tuning | last layer + last 3 blocks | 0.6849 |

Chosen: Stage B (the better one on validation photos). Training photos per dish: 200. Full history: `training_history.csv`.

# Stage A vs Stage B (validation set)

| Stage | What was trained | Best val macro F1 |
|---|---|---|
| A: transfer learning | last layer only | 0.6607 |
| B: fine-tuning | last layer + last 3 blocks | 0.7543 |

Chosen: Stage B (the better one on validation photos). Training photos per dish: 500. Full history: `training_history.csv`.

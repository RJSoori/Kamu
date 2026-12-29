"""Phase 3: confidence and the one-time test.

1. Temperature scaling on the validation photos (calibrates the confidence).
2. Confidence limit: the lowest one where accepted validation answers are at
   least target_accuracy correct. Chosen on validation photos only.
3. The official test photos, once: top-1, top-3, macro F1, F1 per class,
   the 20 most common mix-ups, the share accepted and the accuracy of the
   accepted ones; separately for Food-101 dishes and not_food.

Writes reports/test_results.md, per_class_f1.csv, top_confusions.csv,
wrong_predictions.csv, and models/model_meta.json for the service.
Refuses to test twice unless --again is given (the test set isn't for tuning).

  .venv/Scripts/python src/evaluate.py
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from sklearn.metrics import f1_score
from torch.utils.data import DataLoader

sys.path.insert(0, str(Path(__file__).parent))
from preprocess import softmax  # noqa: E402
from train import MODELS, REPORTS, ROOT, Photos, build_model, load_config, predict  # noqa: E402

MODEL_VERSION = "1.0.0"


def fit_temperature(logits: np.ndarray, targets: np.ndarray) -> float:
    """The single T that makes softmax(logits / T) best match the real answers (lowest NLL)."""
    z, y = torch.tensor(logits), torch.tensor(targets)
    log_t = torch.zeros(1, requires_grad=True)
    opt = torch.optim.LBFGS([log_t], lr=0.1, max_iter=200)

    def closure():
        opt.zero_grad()
        loss = torch.nn.functional.cross_entropy(z / log_t.exp(), y)
        loss.backward()
        return loss

    opt.step(closure)
    return float(log_t.exp())


def choose_threshold(probs: np.ndarray, targets: np.ndarray, target: float) -> tuple[float | None, dict]:
    conf, pred = probs.max(1), probs.argmax(1)
    for t in np.round(np.arange(0.0, 1.0, 0.01), 2):
        accepted = conf >= t
        if accepted.any() and (pred[accepted] == targets[accepted]).mean() >= target:
            return float(t), {"accepted": float(accepted.mean()), "accuracy": float((pred[accepted] == targets[accepted]).mean())}
    return None, {}


def ece(probs: np.ndarray, targets: np.ndarray, bins: int = 15) -> float:
    """Expected calibration error: how far confidence is from real accuracy, on average."""
    conf, correct = probs.max(1), probs.argmax(1) == targets
    edges = np.linspace(0, 1, bins + 1)
    total = 0.0
    for lo, hi in zip(edges[:-1], edges[1:]):
        inside = (conf > lo) & (conf <= hi)
        if inside.any():
            total += inside.mean() * abs(conf[inside].mean() - correct[inside].mean())
    return float(total)


def metrics(probs: np.ndarray, targets: np.ndarray, threshold: float, labels: list[int]) -> dict:
    pred = probs.argmax(1)
    top3 = np.argsort(-probs, axis=1)[:, :3]
    accepted = probs.max(1) >= threshold
    return {
        "photos": int(len(targets)),
        "top1": float((pred == targets).mean()),
        "top3": float((top3 == targets[:, None]).any(1).mean()),
        "macro_f1": float(f1_score(targets, pred, labels=labels, average="macro", zero_division=0)),
        "accepted_share": float(accepted.mean()),
        "accepted_accuracy": float((pred[accepted] == targets[accepted]).mean()) if accepted.any() else float("nan"),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--again", action="store_true", help="test a second time (say why in the report)")
    args = parser.parse_args()

    classes, cfg = load_config()
    final = json.loads((MODELS / "final.json").read_text())
    done_marker = MODELS / "test_done.json"
    if done_marker.exists() and not args.again:
        sys.exit("The test set was already used once (models/test_done.json). Use --again only with a reason.")

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = build_model(len(classes)).to(device)
    model.load_state_dict(torch.load(MODELS / f"stage_{final['stage']}_best.pt", map_location=device))
    manifest = pd.read_csv(ROOT / "data/manifest.csv")

    def logits_for(split: str):
        frame = manifest[manifest.split == split].reset_index(drop=True)
        loader = DataLoader(Photos(frame, classes, cfg, train=False), batch_size=cfg["batch_size"],
                            num_workers=cfg["num_workers"])
        logits, targets = predict(model, loader, device)
        return frame, logits, targets

    # 1-2: everything chosen on validation photos.
    _, val_logits, val_targets = logits_for("val")
    temperature = fit_temperature(val_logits, val_targets)
    val_probs = softmax(val_logits, temperature)
    threshold, val_at = choose_threshold(val_probs, val_targets, cfg["target_accuracy"])
    if threshold is None:
        sys.exit(f"No confidence limit reaches {cfg['target_accuracy']:.0%} on validation photos. Tell the owner.")

    # 3: the test set, once.
    test_frame, test_logits, test_targets = logits_for("test")
    np.savez(MODELS / "test_logits.npz", logits=test_logits, targets=test_targets, paths=test_frame.path.to_numpy())
    probs = softmax(test_logits, temperature)
    pred = probs.argmax(1)
    nf = classes.index("not_food")
    food_ids = [i for i in range(len(classes)) if i != nf]
    is_food = test_targets != nf

    overall = metrics(probs, test_targets, threshold, list(range(len(classes))))
    food = metrics(probs[is_food], test_targets[is_food], threshold, food_ids)
    nf_probs, nf_pred = probs[~is_food], pred[~is_food]
    not_food = {
        "photos": int((~is_food).sum()),
        "recall": float((nf_pred == nf).mean()),
        "accepted_share": float((nf_probs.max(1) >= threshold).mean()),
        "food_called_not_food": float((pred[is_food] == nf).mean()),
    }

    per_class = pd.DataFrame({
        "class": classes,
        "f1": f1_score(test_targets, pred, labels=list(range(len(classes))), average=None, zero_division=0),
        "test_photos": np.bincount(test_targets, minlength=len(classes)),
    }).sort_values("f1")
    per_class.round(4).to_csv(REPORTS / "per_class_f1.csv", index=False)

    wrong = pred != test_targets
    pairs = (pd.DataFrame({"true": np.array(classes)[test_targets[wrong]], "predicted": np.array(classes)[pred[wrong]]})
             .value_counts().head(20).rename("count").reset_index())
    pairs.to_csv(REPORTS / "top_confusions.csv", index=False)

    rng = np.random.default_rng(cfg["seed"])
    shown = rng.choice(np.flatnonzero(wrong), size=min(20, int(wrong.sum())), replace=False)
    pd.DataFrame({
        "path": test_frame.path[shown].to_numpy(),
        "true": np.array(classes)[test_targets[shown]],
        "predicted": np.array(classes)[pred[shown]],
        "confidence": probs[shown].max(1).round(3),
        "accepted": probs[shown].max(1) >= threshold,
    }).to_csv(REPORTS / "wrong_predictions.csv", index=False)

    meta = {
        "model_version": MODEL_VERSION, "stage": final["stage"], "classes": classes,
        "temperature": round(temperature, 4), "threshold": threshold,
        "resize": cfg["resize"], "image_size": cfg["image_size"],
    }
    (MODELS / "model_meta.json").write_text(json.dumps(meta, indent=1))
    done_marker.write_text(json.dumps({"runs": json.loads(done_marker.read_text())["runs"] + 1 if done_marker.exists() else 1}))

    pct = lambda v: f"{v:.1%}"  # noqa: E731
    stage_name = "fine-tuning (Stage B)" if final["stage"] == "b" else "transfer learning (Stage A, last layer only)"
    lines = [
        "# Test results", "",
        f"Made once by `src/evaluate.py` on the official Food-101 test photos plus held-out not_food photos. "
        f"Model {MODEL_VERSION}: EfficientNet-B0, {stage_name}, {final['train_per_class']} training photos per dish.", "",
        "## Chosen on validation photos", "",
        f"- Temperature: {temperature:.3f} (calibration error on validation: {ece(softmax(val_logits), val_targets):.3f} before, {ece(val_probs, val_targets):.3f} after)",
        f"- Confidence limit: {threshold:.2f}, the lowest where accepted validation answers are at least {cfg['target_accuracy']:.0%} correct "
        f"(validation: {pct(val_at['accepted'])} accepted, {pct(val_at['accuracy'])} correct)", "",
        "## Test set", "",
        "| Group | Photos | Top-1 | Top-3 | Macro F1 | Accepted | Correct when accepted |",
        "|---|---|---|---|---|---|---|",
        *[f"| {name} | {m['photos']} | {pct(m['top1'])} | {pct(m['top3'])} | {m['macro_f1']:.3f} | {pct(m['accepted_share'])} | {pct(m['accepted_accuracy'])} |"
          for name, m in (("All classes", overall), ("Food-101 dishes", food))],
        "",
        f"not_food ({not_food['photos']} photos): {pct(not_food['recall'])} recognised as not_food, "
        f"{pct(not_food['accepted_share'])} accepted. Food photos wrongly called not_food: {pct(not_food['food_called_not_food'])}.", "",
        f"Test-set calibration error: {ece(probs, test_targets):.3f}.", "",
        "## 20 most common mix-ups", "", "| True | Predicted | Count |", "|---|---|---|",
        *[f"| {r.true} | {r.predicted} | {r.count} |" for r in pairs.itertuples()], "",
        "## Weakest 10 classes (F1)", "", "| Class | F1 |", "|---|---|",
        *[f"| {r['class']} | {r.f1:.3f} |" for _, r in per_class.head(10).iterrows()], "",
        "Per-class F1: `per_class_f1.csv`. 20 wrong answers to look at: `wrong_predictions.csv`.", "",
        "Not tested: dishes the model was never trained on (no such photos are available yet).",
    ]
    (REPORTS / "test_results.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[5:16]))


if __name__ == "__main__":
    main()

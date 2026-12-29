"""Phase 2: train EfficientNet-B0 on the prepared photos.

Stage A (transfer learning): the pretrained layers are frozen; only a new
last layer, sized from config/classes.yaml, is trained.
Stage B (fine-tuning): starts from the best Stage A model and also trains
the last few blocks, with a much smaller learning rate. BatchNorm layers stay
in eval mode, so their ImageNet statistics are kept.

Both stages: weighted loss for uneven class sizes (no weighted sampler),
early stopping on validation macro F1, fixed seeds, and a checkpoint every
epoch so a stopped run carries on where it left off.

  .venv/Scripts/python src/train.py --time-batch   # time one batch, estimate the run
  .venv/Scripts/python src/train.py                # Stage A then Stage B (resumable)
"""

from __future__ import annotations

import argparse
import json
import random
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import yaml
from PIL import Image
from sklearn.metrics import f1_score
from torch import nn
from torch.utils.data import DataLoader, Dataset
from torchvision import models, transforms

sys.path.insert(0, str(Path(__file__).parent))
from preprocess import MEAN, STD, to_input  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / "models"
REPORTS = ROOT / "reports"


def load_config():
    classes = list(yaml.safe_load((ROOT / "config/classes.yaml").read_text(encoding="utf-8"))["classes"])
    cfg = yaml.safe_load((ROOT / "config/train.yaml").read_text(encoding="utf-8"))
    return classes, cfg


def seed_everything(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)


class Photos(Dataset):
    """Training photos get random changes; validation/test photos go through
    exactly the same steps as the service (preprocess.to_input)."""

    def __init__(self, frame: pd.DataFrame, classes: list[str], cfg: dict, train: bool):
        self.paths = [ROOT / p for p in frame.path]
        self.targets = [classes.index(label) for label in frame.label]
        self.cfg = cfg
        self.augment = transforms.Compose([
            transforms.RandomResizedCrop(cfg["image_size"], scale=(0.5, 1.0)),
            transforms.RandomHorizontalFlip(),
            transforms.RandomRotation(10),
            transforms.ColorJitter(0.2, 0.2, 0.2, 0.02),
            transforms.ToTensor(),
            transforms.Normalize(MEAN.tolist(), STD.tolist()),
        ]) if train else None

    def __len__(self):
        return len(self.paths)

    def __getitem__(self, i):
        image = Image.open(self.paths[i]).convert("RGB")
        if self.augment:
            x = self.augment(image)
        else:
            x = torch.from_numpy(to_input(image, self.cfg["resize"], self.cfg["image_size"]))
        return x, self.targets[i]


def build_model(num_classes: int) -> nn.Module:
    model = models.efficientnet_b0(weights=models.EfficientNet_B0_Weights.IMAGENET1K_V1)
    model.classifier[1] = nn.Linear(model.classifier[1].in_features, num_classes)
    return model


def set_trainable(model: nn.Module, unfreeze_blocks: int) -> None:
    """Freezes everything except the last layer and the last `unfreeze_blocks` feature blocks."""
    for p in model.parameters():
        p.requires_grad = False
    for p in model.classifier.parameters():
        p.requires_grad = True
    if unfreeze_blocks:
        for block in model.features[-unfreeze_blocks:]:
            for p in block.parameters():
                p.requires_grad = True
    # BatchNorm weights stay frozen too: with small batches they'd drift.
    for m in model.modules():
        if isinstance(m, nn.BatchNorm2d):
            for p in m.parameters():
                p.requires_grad = False


def train_mode(model: nn.Module) -> None:
    model.train()
    for m in model.modules():
        if isinstance(m, nn.BatchNorm2d):
            m.eval()  # keep the ImageNet running statistics


@torch.no_grad()
def predict(model: nn.Module, loader: DataLoader, device) -> tuple[np.ndarray, np.ndarray]:
    model.eval()
    logits, targets = [], []
    for x, y in loader:
        with torch.autocast(device.type, dtype=torch.float16, enabled=device.type == "cuda"):
            out = model(x.to(device, non_blocking=True))
        logits.append(out.float().cpu())
        targets.append(y)
    return torch.cat(logits).numpy(), torch.cat(targets).numpy()


def class_weights(targets: list[int], n: int) -> torch.Tensor:
    counts = np.bincount(targets, minlength=n).astype(np.float32)
    return torch.tensor(len(targets) / (n * counts), dtype=torch.float32)


def run_stage(name: str, model, loaders, weights, stage_cfg, device, history: list) -> float:
    """Trains one stage with early stopping; returns the best validation macro F1."""
    last, best_path = MODELS / f"stage_{name}_last.pt", MODELS / f"stage_{name}_best.pt"
    params = [p for p in model.parameters() if p.requires_grad]
    optimizer = torch.optim.AdamW(params, lr=stage_cfg["lr"], weight_decay=1e-4)
    scaler = torch.amp.GradScaler(enabled=device.type == "cuda")
    loss_fn = nn.CrossEntropyLoss(weight=weights.to(device))
    start, best, stale = 0, -1.0, 0

    if last.exists():  # resume
        state = torch.load(last, map_location=device, weights_only=False)
        model.load_state_dict(state["model"])
        optimizer.load_state_dict(state["optimizer"])
        start, best, stale = state["epoch"] + 1, state["best"], state["stale"]
        history[:] = state["history"]
        print(f"stage {name}: resuming at epoch {start + 1}, best val macro F1 {best:.4f}")
        if stale >= stage_cfg["patience"]:
            return best

    for epoch in range(start, stage_cfg["epochs"]):
        began = time.time()
        train_mode(model)
        total, count = 0.0, 0
        for x, y in loaders["train"]:
            x, y = x.to(device, non_blocking=True), y.to(device, non_blocking=True)
            optimizer.zero_grad(set_to_none=True)
            with torch.autocast(device.type, dtype=torch.float16, enabled=device.type == "cuda"):
                loss = loss_fn(model(x), y)
            scaler.scale(loss).backward()
            scaler.step(optimizer)
            scaler.update()
            total, count = total + loss.item() * len(y), count + len(y)

        logits, targets = predict(model, loaders["val"], device)
        pred = logits.argmax(1)
        f1 = f1_score(targets, pred, average="macro")
        row = {"stage": name, "epoch": epoch + 1, "train_loss": round(total / count, 4),
               "val_top1": round(float((pred == targets).mean()), 4), "val_macro_f1": round(float(f1), 4),
               "seconds": round(time.time() - began)}
        history.append(row)
        print(row, flush=True)

        if f1 > best:
            best, stale = f1, 0
            torch.save(model.state_dict(), best_path)
        else:
            stale += 1
        torch.save({"model": model.state_dict(), "optimizer": optimizer.state_dict(), "epoch": epoch,
                    "best": best, "stale": stale, "history": history}, last)
        if stale >= stage_cfg["patience"]:
            print(f"stage {name}: early stop after epoch {epoch + 1}")
            break
    return best


def time_one_batch(model, loaders, weights, cfg, device) -> None:
    """Measures one training step per stage and estimates each epoch."""
    loss_fn = nn.CrossEntropyLoss(weight=weights.to(device))
    n_train = len(loaders["train"].dataset)
    x, y = next(iter(loaders["train"]))
    x, y = x.to(device), y.to(device)
    for stage, blocks in (("A", 0), ("B", cfg["stage_b"]["unfreeze_blocks"])):
        set_trainable(model, blocks)
        train_mode(model)
        opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=1e-4)
        for i in range(4):  # first steps warm up CUDA
            if i == 1:
                torch.cuda.synchronize() if device.type == "cuda" else None
                began = time.time()
            with torch.autocast(device.type, dtype=torch.float16, enabled=device.type == "cuda"):
                loss = loss_fn(model(x), y)
            opt.zero_grad()
            loss.backward()
            opt.step()
        torch.cuda.synchronize() if device.type == "cuda" else None
        per_batch = (time.time() - began) / 3
        print(f"stage {stage}: {per_batch:.3f}s per batch of {len(y)} on the GPU "
              f"-> about {per_batch * n_train / len(y) / 60:.1f} min per epoch (not counting photo loading)")
    began = time.time()
    for i, _ in enumerate(loaders["train"]):
        if i == 20:
            break
    print(f"photo loading: {(time.time() - began) / 20:.3f}s per batch with {cfg['num_workers']} workers")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--time-batch", action="store_true")
    args = parser.parse_args()

    classes, cfg = load_config()
    seed_everything(cfg["seed"])
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"device: {torch.cuda.get_device_name(0) if device.type == 'cuda' else 'cpu'}")

    manifest = pd.read_csv(ROOT / "data/manifest.csv")
    datasets = {s: Photos(manifest[manifest.split == s], classes, cfg, train=s == "train") for s in ("train", "val")}
    generator = torch.Generator().manual_seed(cfg["seed"])
    loaders = {
        s: DataLoader(d, batch_size=cfg["batch_size"], shuffle=s == "train", generator=generator if s == "train" else None,
                      num_workers=cfg["num_workers"] if s == "train" else cfg["val_workers"],
                      pin_memory=True, persistent_workers=True)
        for s, d in datasets.items()
    }
    weights = class_weights(datasets["train"].targets, len(classes))
    model = build_model(len(classes)).to(device)
    MODELS.mkdir(exist_ok=True)
    REPORTS.mkdir(exist_ok=True)

    if args.time_batch:
        time_one_batch(model, loaders, weights, cfg, device)
        return

    history: list = []
    set_trainable(model, 0)
    best_a = run_stage("a", model, loaders, weights, cfg["stage_a"], device, history)
    history_a = list(history)

    model.load_state_dict(torch.load(MODELS / "stage_a_best.pt", map_location=device))
    set_trainable(model, cfg["stage_b"]["unfreeze_blocks"])
    history_b: list = []
    best_b = run_stage("b", model, loaders, weights, cfg["stage_b"], device, history_b)

    pd.DataFrame(history_a + history_b).to_csv(REPORTS / "training_history.csv", index=False)
    chosen = "b" if best_b > best_a else "a"
    (MODELS / "final.json").write_text(json.dumps({
        "stage": chosen, "val_macro_f1": {"a": round(best_a, 4), "b": round(best_b, 4)},
        "classes": classes, "train_per_class": cfg["train_per_class"],
    }, indent=1))
    (REPORTS / "stage_comparison.md").write_text(
        "# Stage A vs Stage B (validation set)\n\n"
        "| Stage | What was trained | Best val macro F1 |\n|---|---|---|\n"
        f"| A: transfer learning | last layer only | {best_a:.4f} |\n"
        f"| B: fine-tuning | last layer + last {cfg['stage_b']['unfreeze_blocks']} blocks | {best_b:.4f} |\n\n"
        f"Chosen: Stage {chosen.upper()} (the better one on validation photos). "
        f"Training photos per dish: {cfg['train_per_class']}. Full history: `training_history.csv`.\n",
        encoding="utf-8")
    print(f"best val macro F1: A {best_a:.4f}, B {best_b:.4f} -> using stage {chosen.upper()}")


if __name__ == "__main__":
    main()

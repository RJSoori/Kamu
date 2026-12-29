"""Phase 5a: export the chosen model to ONNX and check that ONNX Runtime gives
the same answers as PyTorch on the same 200 test photos (same preprocessing).

Writes models/dish_model.onnx and reports/onnx_check.md.

  .venv/Scripts/python src/export_onnx.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import onnxruntime as ort
import pandas as pd
import torch
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from preprocess import softmax, to_input  # noqa: E402
from train import MODELS, REPORTS, ROOT, build_model, load_config  # noqa: E402

ONNX_PATH = MODELS / "dish_model.onnx"


def main() -> None:
    classes, cfg = load_config()
    meta = json.loads((MODELS / "model_meta.json").read_text())
    model = build_model(len(classes))
    model.load_state_dict(torch.load(MODELS / f"stage_{meta['stage']}_best.pt", map_location="cpu"))
    model.eval()

    dummy = torch.zeros(1, 3, cfg["image_size"], cfg["image_size"])
    torch.onnx.export(model, dummy, ONNX_PATH, input_names=["image"], output_names=["logits"],
                      dynamic_axes={"image": {0: "batch"}, "logits": {0: "batch"}}, opset_version=17, dynamo=False)

    manifest = pd.read_csv(ROOT / "data/manifest.csv")
    sample = manifest[manifest.split == "test"].sample(200, random_state=cfg["seed"])
    batch = np.stack([to_input(Image.open(ROOT / p).convert("RGB"), cfg["resize"], cfg["image_size"]) for p in sample.path])

    with torch.no_grad():
        torch_probs = softmax(model(torch.from_numpy(batch)).numpy(), meta["temperature"])
    session = ort.InferenceSession(str(ONNX_PATH), providers=["CPUExecutionProvider"])
    onnx_probs = softmax(session.run(None, {"image": batch})[0], meta["temperature"])

    max_diff = float(np.abs(torch_probs - onnx_probs).max())
    same_top1 = float((torch_probs.argmax(1) == onnx_probs.argmax(1)).mean())
    same_accept = float(((torch_probs.max(1) >= meta["threshold"]) == (onnx_probs.max(1) >= meta["threshold"])).mean())
    size_mb = ONNX_PATH.stat().st_size / 1e6
    (REPORTS / "onnx_check.md").write_text(
        "# PyTorch vs ONNX check\n\n"
        f"200 test photos, same preprocessing (`src/preprocess.py`), both on CPU.\n\n"
        f"- Same top-1 answer: {same_top1:.1%}\n"
        f"- Same accept/unsure decision: {same_accept:.1%}\n"
        f"- Largest difference in any probability: {max_diff:.2e}\n"
        f"- ONNX file: {size_mb:.1f} MB (opset 17)\n", encoding="utf-8")
    print(f"same top-1 {same_top1:.1%}, same decision {same_accept:.1%}, max prob diff {max_diff:.2e}, {size_mb:.1f} MB")
    assert same_top1 == 1.0 and max_diff < 1e-3, "ONNX doesn't match PyTorch"


if __name__ == "__main__":
    main()

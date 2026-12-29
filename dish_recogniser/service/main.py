"""Dish recogniser service: GET /health and POST /predict.

POST /predict takes one photo as the raw request body (JPEG, PNG or WebP)
and an X-Service-Secret header that only the recognise-dish Edge Function
knows. The photo is read into memory, never written to disk or logged.

  DISH_SERVICE_SECRET=... MODEL_DIR=../models uvicorn main:create_app --factory --port 8000
"""

from __future__ import annotations

import hmac
import json
import os
import sys
from pathlib import Path

import numpy as np
from fastapi import FastAPI, Header, HTTPException, Request

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))              # in Docker, preprocess.py sits next to this file
sys.path.insert(0, str(HERE.parent / "src"))  # in the repo, it's in src/
from preprocess import load_rgb, softmax, to_input  # noqa: E402

MAX_BYTES = 5 * 1024 * 1024  # same limit as the owner app's photo upload


def sniff_type(data: bytes) -> str | None:
    """The real file type from its first bytes, not from a name or header."""
    if data[:3] == b"\xff\xd8\xff":
        return "image/jpeg"
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return "image/png"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    return None


class OnnxModel:
    def __init__(self, model_dir: Path):
        import onnxruntime as ort

        self.meta = json.loads((model_dir / "model_meta.json").read_text())
        self.session = ort.InferenceSession(str(model_dir / "dish_model.onnx"), providers=["CPUExecutionProvider"])

    def logits(self, batch: np.ndarray) -> np.ndarray:
        return self.session.run(None, {"image": batch})[0]


def create_app(model=None, secret: str | None = None) -> FastAPI:
    secret = secret if secret is not None else os.environ.get("DISH_SERVICE_SECRET", "")
    if len(secret) < 16:
        raise RuntimeError("Set DISH_SERVICE_SECRET (at least 16 characters).")
    model = model or OnnxModel(Path(os.environ.get("MODEL_DIR", HERE.parent / "models")))
    meta = model.meta
    app = FastAPI(title="Kamu dish recogniser", docs_url=None, redoc_url=None, openapi_url=None)

    @app.get("/health")
    def health():
        return {"status": "ok", "model_version": meta["model_version"], "classes": len(meta["classes"])}

    @app.post("/predict")
    async def predict(request: Request, x_service_secret: str = Header(default="")):
        if not hmac.compare_digest(x_service_secret.encode(), secret.encode()):
            raise HTTPException(401, "Missing or wrong service secret")

        data = bytearray()
        async for chunk in request.stream():
            data += chunk
            if len(data) > MAX_BYTES:
                raise HTTPException(413, "Photo is larger than 5 MB")
        data = bytes(data)
        if sniff_type(data) is None:
            raise HTTPException(415, "Send a JPEG, PNG or WebP photo")
        try:
            image = load_rgb(data)
        except ValueError:
            raise HTTPException(422, "The photo couldn't be read") from None

        x = to_input(image, meta["resize"], meta["image_size"])[None]
        probs = softmax(model.logits(x), meta["temperature"])[0]
        order = np.argsort(-probs)[:3]
        top3 = [{"label": meta["classes"][i], "confidence": round(float(probs[i]), 4)} for i in order]
        return {
            "label": top3[0]["label"],
            "confidence": top3[0]["confidence"],
            "accepted": bool(probs[order[0]] >= meta["threshold"]),
            "top3": top3,
            "model_version": meta["model_version"],
        }

    return app


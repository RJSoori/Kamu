"""Service tests with a fake model (no trained model needed): a good photo,
a broken file, a file that is too large, a wrong file type, a missing
secret and an unsure result. One more test runs the real ONNX model when
models/dish_model.onnx exists."""

import io
import sys
from pathlib import Path

import numpy as np
import pytest
from fastapi.testclient import TestClient
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "service"))
from main import MAX_BYTES, create_app  # noqa: E402

SECRET = "test-secret-1234567890"
CLASSES = ["pizza", "sushi", "ramen", "not_food"]


class FakeModel:
    def __init__(self, logits):
        self.meta = {"model_version": "test", "classes": CLASSES, "temperature": 1.0,
                     "threshold": 0.6, "resize": 256, "image_size": 224}
        self._logits = np.array([logits], dtype=np.float32)

    def logits(self, batch):
        assert batch.shape == (1, 3, 224, 224) and batch.dtype == np.float32
        return self._logits


def photo(fmt="JPEG", size=(320, 240)) -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", size, (200, 120, 40)).save(buf, fmt)
    return buf.getvalue()


def client(logits=(5.0, 0.0, 0.0, 0.0)) -> TestClient:
    return TestClient(create_app(FakeModel(list(logits)), secret=SECRET))


def post(c, body, secret=SECRET):
    headers = {"Content-Type": "application/octet-stream"}
    if secret is not None:
        headers["X-Service-Secret"] = secret
    return c.post("/predict", content=body, headers=headers)


def test_health():
    r = client().get("/health")
    assert r.status_code == 200 and r.json()["status"] == "ok"


@pytest.mark.parametrize("fmt", ["JPEG", "PNG", "WEBP"])
def test_good_photo_is_accepted(fmt):
    r = post(client(), photo(fmt))
    assert r.status_code == 200
    body = r.json()
    assert body["label"] == "pizza" and body["accepted"] is True
    assert [t["label"] for t in body["top3"]] == ["pizza", "sushi", "ramen"]
    assert body["model_version"] == "test"


def test_unsure_result_is_not_accepted():
    body = post(client((1.0, 0.9, 0.8, 0.0)), photo()).json()
    assert body["accepted"] is False and body["confidence"] < 0.6
    assert len(body["top3"]) == 3


def test_missing_or_wrong_secret():
    assert post(client(), photo(), secret=None).status_code == 401
    assert post(client(), photo(), secret="wrong-secret-000000").status_code == 401


def test_broken_file():
    broken = photo()[:200]  # a JPEG cut short: right first bytes, unreadable body
    assert post(client(), broken).status_code == 422


def test_wrong_file_type_is_checked_by_content():
    assert post(client(), b"GIF89a" + b"\0" * 100).status_code == 415
    assert post(client(), b"%PDF-1.7 not an image").status_code == 415


def test_too_large():
    assert post(client(), b"\xff\xd8\xff" + b"\0" * MAX_BYTES).status_code == 413


def test_too_many_pixels():
    buf = io.BytesIO()
    Image.new("L", (8000, 6000)).save(buf, "PNG")  # 48 MP but a small file
    assert post(client(), buf.getvalue()).status_code == 422


def test_short_secret_is_refused():
    with pytest.raises(RuntimeError):
        create_app(FakeModel([1, 0, 0, 0]), secret="short")


@pytest.mark.skipif(not (ROOT / "models/dish_model.onnx").exists(), reason="no trained model yet")
def test_real_model_answers():
    import os
    os.environ["MODEL_DIR"] = str(ROOT / "models")
    c = TestClient(create_app(secret=SECRET))
    classes = __import__("json").loads((ROOT / "models/model_meta.json").read_text())["classes"]
    body = post(c, photo()).json()
    assert body["label"] in classes
    assert 0 <= body["confidence"] <= 1 and len(body["top3"]) == 3

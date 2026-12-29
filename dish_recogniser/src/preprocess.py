"""Photo loading and the model's input steps, shared by training (val/test),
evaluation, the ONNX check and the FastAPI service, so all of them prepare a
photo in exactly the same way. Needs only Pillow and NumPy (no torch), so the
service image stays small."""

from __future__ import annotations

import io
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps

# ImageNet statistics: the pretrained EfficientNet-B0 expects them.
MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)
STD = np.array([0.229, 0.224, 0.225], dtype=np.float32)

# A pixel limit as well as a byte limit: a small file can still decode to a huge image.
MAX_PIXELS = 40_000_000


def load_rgb(source: str | Path | bytes) -> Image.Image:
    """Opens a photo, applies its EXIF rotation and returns plain RGB pixels.
    The returned image carries no EXIF (which can hold a GPS location).
    Raises ValueError for broken or oversized files."""
    data = source if isinstance(source, bytes) else Path(source).read_bytes()
    try:
        with Image.open(io.BytesIO(data)) as probe:
            if probe.width * probe.height > MAX_PIXELS:
                raise ValueError("image has too many pixels")
            probe.verify()  # catches truncated or corrupt files
        image = Image.open(io.BytesIO(data))
        image = ImageOps.exif_transpose(image)
        return image.convert("RGB")
    except ValueError:
        raise
    except Exception as err:  # Pillow raises many types for bad files
        raise ValueError(f"not a readable image: {err}") from err


def resize_short_side(image: Image.Image, size: int) -> Image.Image:
    w, h = image.size
    scale = size / min(w, h)
    return image.resize((max(size, round(w * scale)), max(size, round(h * scale))), Image.BILINEAR)


def to_input(image: Image.Image, resize: int = 256, crop: int = 224) -> np.ndarray:
    """RGB photo -> float32 array (3, crop, crop): short side to `resize`,
    centre crop, scale to 0-1, ImageNet normalisation."""
    image = resize_short_side(image, resize)
    w, h = image.size
    left, top = (w - crop) // 2, (h - crop) // 2
    image = image.crop((left, top, left + crop, top + crop))
    pixels = np.asarray(image, dtype=np.float32) / 255.0
    return ((pixels - MEAN) / STD).transpose(2, 0, 1).copy()


def softmax(logits: np.ndarray, temperature: float = 1.0) -> np.ndarray:
    z = logits / temperature
    z = z - z.max(axis=-1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=-1, keepdims=True)

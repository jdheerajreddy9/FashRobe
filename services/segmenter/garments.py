"""GPU-free helpers: merge detections across prompts and cut garments out.

Kept separate from app.py so they can be tested without a GPU or Modal.
"""

import io
from dataclasses import dataclass

import numpy as np
from PIL import Image

# Text prompts sent to SAM 3, mapped to FashRobe categories. Several prompts
# can match the same garment ("shirt" and "t-shirt"); `merge` keeps the best.
PROMPTS: dict[str, str] = {
    "t-shirt": "t-shirt",
    "shirt": "shirt",
    "sweater": "sweater",
    "hoodie": "hoodie",
    "jacket": "jacket",
    "coat": "coat",
    "blazer": "blazer",
    "dress": "dress",
    "skirt": "skirt",
    "jeans": "jeans",
    "trousers": "trousers",
    "shorts": "shorts",
    "sneakers": "sneakers",
    "boots": "boots",
    "shoes": "loafers",
    "handbag": "bag",
    "hat": "hat",
    "belt": "belt",
    "scarf": "scarf",
}


@dataclass
class Detection:
    label: str  # FashRobe category
    score: float
    mask: np.ndarray  # bool, H x W
    box: tuple[int, int, int, int]  # x0, y0, x1, y1


def iou(a: np.ndarray, b: np.ndarray) -> float:
    inter = np.logical_and(a, b).sum()
    union = np.logical_or(a, b).sum()
    return float(inter / union) if union else 0.0


def merge(detections: list[Detection], overlap: float = 0.6, min_area: float = 0.005) -> list[Detection]:
    """Highest score wins when two masks overlap; drop specks smaller than min_area of the image."""
    kept: list[Detection] = []
    for d in sorted(detections, key=lambda d: d.score, reverse=True):
        if d.mask.mean() < min_area:
            continue
        if all(iou(d.mask, k.mask) < overlap for k in kept):
            kept.append(d)
    return kept


def cutout(image: Image.Image, det: Detection, pad: int = 8) -> bytes:
    """RGBA PNG of the garment alone, cropped to its box, background transparent."""
    rgba = image.convert("RGBA")
    alpha = Image.fromarray((det.mask * 255).astype(np.uint8), mode="L")
    rgba.putalpha(alpha)
    x0, y0, x1, y1 = det.box
    w, h = rgba.size
    crop = rgba.crop((max(0, x0 - pad), max(0, y0 - pad), min(w, x1 + pad), min(h, y1 + pad)))
    buf = io.BytesIO()
    crop.save(buf, format="PNG", optimize=True)
    return buf.getvalue()

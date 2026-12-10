"""Attribute tagging and embeddings with Marqo-FashionSigLIP (Apache-2.0).

Install the optional ML extras to enable it:  uv sync --group ml
Without them, `tag` uses the segmentation label for the category and reads the
main colours straight from the cut-out's pixels.
"""

from dataclasses import dataclass, field
from functools import lru_cache

CATEGORIES = {
    "t-shirt": "top",
    "shirt": "top",
    "blouse": "top",
    "sweater": "top",
    "hoodie": "top",
    "jacket": "outerwear",
    "coat": "outerwear",
    "blazer": "outerwear",
    "jeans": "bottom",
    "trousers": "bottom",
    "chinos": "bottom",
    "shorts": "bottom",
    "skirt": "bottom",
    "dress": "one_piece",
    "jumpsuit": "one_piece",
    "sneakers": "shoes",
    "boots": "shoes",
    "loafers": "shoes",
    "sandals": "shoes",
    "heels": "shoes",
    "bag": "accessory",
    "hat": "accessory",
    "belt": "accessory",
    "scarf": "accessory",
}
COLORS = [
    "black",
    "white",
    "grey",
    "navy",
    "blue",
    "light blue",
    "beige",
    "brown",
    "olive",
    "green",
    "red",
    "burgundy",
    "pink",
    "yellow",
    "orange",
    "purple",
]
PATTERNS = ["solid", "striped", "checked", "floral", "graphic print", "polka dot", "camouflage"]
MATERIALS = ["cotton", "denim", "wool", "linen", "leather", "knit", "silk", "synthetic"]


@dataclass
class Tags:
    category: str
    slot: str
    colors: list[str] = field(default_factory=list)
    pattern: str | None = None
    material: str | None = None
    embedding: list[float] | None = None


@lru_cache
def _model():
    import open_clip  # optional dependency group "ml"

    model, _, preprocess = open_clip.create_model_and_transforms("hf-hub:Marqo/marqo-fashionSigLIP")
    tokenizer = open_clip.get_tokenizer("hf-hub:Marqo/marqo-fashionSigLIP")
    model.eval()
    return model, preprocess, tokenizer


def _best(image_features, labels: list[str], prefix: str, k: int = 1) -> list[str]:
    import torch

    model, _, tokenizer = _model()
    with torch.no_grad():
        text = model.encode_text(tokenizer([f"{prefix} {label}" for label in labels]), normalize=True)
        probs = (100.0 * image_features @ text.T).softmax(dim=-1)[0]
    return [labels[i] for i in probs.topk(k).indices.tolist()]


# Reference RGB values for naming a garment's colours without ML.
COLOR_RGB: dict[str, tuple[int, int, int]] = {
    "black": (25, 25, 25), "white": (240, 240, 240), "grey": (128, 128, 128), "navy": (30, 40, 80),
    "blue": (50, 90, 190), "light blue": (150, 190, 230), "beige": (215, 195, 160), "brown": (110, 70, 40),
    "olive": (100, 105, 50), "green": (50, 140, 70), "red": (190, 35, 40), "burgundy": (110, 25, 40),
    "pink": (235, 150, 180), "yellow": (235, 205, 60), "orange": (235, 125, 40), "purple": (110, 60, 150),
}  # fmt: skip


def dominant_colors(png: bytes, k: int = 2) -> list[str]:
    """Name the k most common colours among the cut-out's opaque pixels."""
    import io
    from collections import Counter

    from PIL import Image

    img = Image.open(io.BytesIO(png)).convert("RGBA")
    img.thumbnail((96, 96))
    counts: Counter[str] = Counter()
    for r, g, b, a in img.getdata():
        if a < 128:
            continue
        name = min(COLOR_RGB, key=lambda c: sum((x - y) ** 2 for x, y in zip((r, g, b), COLOR_RGB[c], strict=True)))
        counts[name] += 1
    total = sum(counts.values()) or 1
    # Keep a second colour only if it covers a real share of the garment.
    return [c for i, (c, n) in enumerate(counts.most_common(k)) if i == 0 or n / total > 0.2]


def tag(png: bytes, hint: str = "unknown") -> Tags:
    known = hint if hint in CATEGORIES else None
    try:
        import io

        import torch
        from PIL import Image

        model, preprocess, _ = _model()
    except ImportError:
        category = known or "unknown"
        return Tags(category=category, slot=CATEGORIES.get(category, "top"), colors=dominant_colors(png))

    image = preprocess(Image.open(io.BytesIO(png)).convert("RGB")).unsqueeze(0)
    with torch.no_grad():
        features = model.encode_image(image, normalize=True)
    # SAM 3's label is usually right; fall back to zero-shot only when it had none.
    category = known or _best(features, list(CATEGORIES), "a photo of a")[0]
    return Tags(
        category=category,
        slot=CATEGORIES[category],
        colors=_best(features, COLORS, "a garment in the colour", k=2),
        pattern=_best(features, PATTERNS, "a garment with a pattern:")[0],
        material=_best(features, MATERIALS, "a garment made of")[0],
        embedding=features[0].tolist(),
    )

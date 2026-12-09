"""Attribute tagging and embeddings with Marqo-FashionSigLIP (Apache-2.0).

Install the optional ML extras to enable it:  uv sync --group ml
Without them, `tag` falls back to the segmentation label so the pipeline runs.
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


def tag(png: bytes, hint: str = "unknown") -> Tags:
    try:
        import io

        import torch
        from PIL import Image

        model, preprocess, _ = _model()
    except ImportError:
        category = hint if hint in CATEGORIES else "unknown"
        return Tags(category=category, slot=CATEGORIES.get(category, "top"))

    image = preprocess(Image.open(io.BytesIO(png)).convert("RGB")).unsqueeze(0)
    with torch.no_grad():
        features = model.encode_image(image, normalize=True)
    category = _best(features, list(CATEGORIES), "a photo of a")[0]
    return Tags(
        category=category,
        slot=CATEGORIES[category],
        colors=_best(features, COLORS, "a garment in the colour", k=2),
        pattern=_best(features, PATTERNS, "a garment with a pattern:")[0],
        material=_best(features, MATERIALS, "a garment made of")[0],
        embedding=features[0].tolist(),
    )

"""Garment detection and cut-out.

Production: SAM 3 (facebook/sam3) with text prompts, hosted on a serverless GPU
(Modal or Replicate). This module calls that endpoint over HTTP so the API and
worker stay CPU-only. Check SAM 3's licence before a commercial launch.

Until the GPU endpoint exists, `segment` returns the whole photo as one garment
so the rest of the pipeline can be built and tested.
"""

from dataclasses import dataclass

import httpx

from app.config import get_settings

GARMENT_PROMPTS = [
    "shirt",
    "t-shirt",
    "sweater",
    "jacket",
    "coat",
    "dress",
    "skirt",
    "jeans",
    "trousers",
    "shorts",
    "sneakers",
    "shoes",
    "boots",
    "bag",
    "hat",
]


@dataclass
class Garment:
    label: str  # the text prompt that matched
    score: float
    png: bytes  # RGBA cut-out, background transparent


async def segment(image: bytes) -> list[Garment]:
    s = get_settings()
    if not s.segmentation_url:
        return [Garment(label="unknown", score=0.0, png=image)]

    async with httpx.AsyncClient(timeout=120) as client:
        res = await client.post(
            s.segmentation_url,
            headers={"Authorization": f"Bearer {s.segmentation_token}"},
            files={"image": ("photo.jpg", image, "image/jpeg")},
            data={"prompts": ",".join(GARMENT_PROMPTS)},
        )
        res.raise_for_status()
    # Expected response: [{"label": str, "score": float, "png_b64": str}, ...]
    import base64

    return [Garment(label=g["label"], score=g["score"], png=base64.b64decode(g["png_b64"])) for g in res.json()]

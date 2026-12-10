"""Garment detection and cut-out.

Production: SAM 3 (facebook/sam3) with text prompts, running on a Modal GPU
(see services/segmenter). The API and worker stay CPU-only and call it over
HTTPS with a Modal proxy token. Check SAM 3's licence before a commercial launch.

Until SEGMENTATION_URL is set, `segment` returns the whole photo as one garment
so the rest of the pipeline still works.
"""

import base64
from dataclasses import dataclass

import httpx

from app.config import get_settings


@dataclass
class Garment:
    label: str  # FashRobe category the segmenter matched
    score: float
    png: bytes  # RGBA cut-out, background transparent


async def segment(image: bytes) -> list[Garment]:
    s = get_settings()
    if not s.segmentation_url:
        return [Garment(label="unknown", score=0.0, png=image)]

    async with httpx.AsyncClient(timeout=180) as client:  # first call after idle includes GPU start-up
        res = await client.post(
            s.segmentation_url,
            headers={"Authorization": f"Bearer {s.segmentation_token}"},  # "<token id>.<token secret>"
            json={"image_b64": base64.b64encode(image).decode()},
        )
        res.raise_for_status()

    garments = [Garment(g["label"], g["score"], base64.b64decode(g["png_b64"])) for g in res.json()]
    # Nothing recognised: keep the whole photo so the scan isn't lost.
    return garments or [Garment(label="unknown", score=0.0, png=image)]

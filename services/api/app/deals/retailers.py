"""Retailers the deal finder may suggest. The stylist picks among them per gap.

Affiliate networks here are as reported by third-party directories; confirm
each when applying. Add a store by appending a row and wiring its feed source.
"""

from dataclasses import dataclass
from typing import Literal

Tier = Literal["budget", "mid"]


@dataclass(frozen=True)
class Retailer:
    key: str
    name: str
    tier: Tier
    categories: frozenset[str]
    networks: tuple[str, ...]  # where its product feed can come from


RETAILERS: tuple[Retailer, ...] = (
    Retailer(
        "hm",
        "H&M",
        "budget",
        frozenset({"top", "bottom", "outerwear", "one_piece", "shoes", "accessory"}),
        ("rakuten", "flexoffers"),
    ),
    Retailer(
        "old_navy",
        "Old Navy",
        "budget",
        frozenset({"top", "bottom", "outerwear", "one_piece", "shoes", "accessory"}),
        ("flexoffers",),
    ),
    Retailer(
        "aeropostale",
        "Aeropostale",
        "budget",
        frozenset({"top", "bottom", "outerwear", "shoes", "accessory"}),
        ("partnerize", "flexoffers", "sovrn"),
    ),
    Retailer(
        "abercrombie",
        "Abercrombie & Fitch",
        "mid",
        frozenset({"top", "bottom", "outerwear", "one_piece", "accessory"}),
        ("impact",),
    ),
)


def retailers_for(slot: str, max_tier: Tier = "mid") -> list[Retailer]:
    order = {"budget": 0, "mid": 1}
    return [r for r in RETAILERS if slot in r.categories and order[r.tier] <= order[max_tier]]

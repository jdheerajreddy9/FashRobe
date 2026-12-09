"""Deal sources: one adapter per affiliate network or aggregator.

Official feeds and APIs only, never scraping retailer sites. Each adapter
returns normalised offers; the worker stores them as products + price points.
"""

from dataclasses import dataclass
from decimal import Decimal
from typing import Protocol


@dataclass
class Offer:
    source: str
    external_id: str
    retailer: str
    title: str
    brand: str | None
    price: Decimal
    currency: str
    affiliate_url: str
    image_url: str | None


class DealSource(Protocol):
    name: str

    async def search(self, query: str, retailers: list[str], max_price: Decimal | None = None) -> list[Offer]: ...

    async def price(self, external_id: str) -> Offer | None: ...


# Milestone 6: implement the first aggregator adapter (FlexOffers or Sovrn
# Commerce, whichever approves first), then direct networks as needed.
SOURCES: dict[str, DealSource] = {}

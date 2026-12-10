"""API shapes. Keep apps/mobile/src/types/api.ts in step until it is generated."""

import uuid
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Slot = Literal["top", "outerwear", "bottom", "shoes", "accessory", "one_piece"]


class ItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    category: str
    slot: Slot
    colors: list[str]
    pattern: str | None
    material: str | None
    formality: int | None
    seasons: list[str]
    cutout_url: str | None = None
    status: Literal["active", "laundry", "donated"]


class ItemUpdate(BaseModel):
    category: str | None = None
    slot: Slot | None = None
    colors: list[str] | None = None
    pattern: str | None = None
    material: str | None = None
    formality: int | None = Field(default=None, ge=1, le=5)
    seasons: list[str] | None = None
    status: Literal["active", "laundry", "donated"] | None = None


class ScanOut(BaseModel):
    id: uuid.UUID
    status: Literal["uploaded", "processing", "done", "failed"]
    upload_url: str | None = None
    item_ids: list[uuid.UUID] = []


class OutfitRequest(BaseModel):
    occasion: str
    temperature_c: float | None = None


class OutfitSuggestion(BaseModel):
    item_ids: list[uuid.UUID]
    reason: str


class DealOut(BaseModel):
    product_id: uuid.UUID
    title: str
    brand: str | None
    price: Decimal
    currency: str
    affiliate_url: str
    image_url: str | None
    below_target: bool


BodyShape = Literal["slim", "regular", "curvy", "broad"]
Hair = Literal["buzz", "short", "long", "bun", "curly"]


class AvatarLook(BaseModel):
    body_shape: BodyShape = "regular"
    skin_tone: str = Field(default="#C68E6A", pattern=r"^#[0-9A-Fa-f]{6}$")
    hair: Hair = "short"
    hair_color: str = Field(default="#2B1D14", pattern=r"^#[0-9A-Fa-f]{6}$")


class OutfitIn(BaseModel):
    name: str | None = Field(default=None, max_length=60)
    item_ids: list[uuid.UUID] = Field(min_length=1, max_length=8)
    occasion: str | None = None


class OutfitOut(BaseModel):
    id: uuid.UUID
    name: str | None
    item_ids: list[uuid.UUID]
    occasion: str | None
    source: Literal["ai", "manual"]

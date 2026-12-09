"""Occasion outfits: Python builds valid candidates, Claude picks and explains.

Giving Claude a short list of real combinations keeps it grounded in clothes
the user owns, and keeps token use small.
"""

import itertools
import uuid
from dataclasses import dataclass

from anthropic import AsyncAnthropic
from pydantic import BaseModel

from app.config import get_settings

# Formality range (1 lounge .. 5 black tie) each occasion accepts.
OCCASION_FORMALITY: dict[str, tuple[int, int]] = {
    "gym": (1, 1),
    "casual": (1, 3),
    "travel": (1, 3),
    "office": (3, 4),
    "date night": (2, 4),
    "wedding": (4, 5),
}


@dataclass(frozen=True)
class Piece:
    id: uuid.UUID
    category: str
    slot: str
    colors: tuple[str, ...]
    formality: int | None


def candidates(pieces: list[Piece], occasion: str, limit: int = 20) -> list[list[Piece]]:
    """All top+bottom+shoes (or one-piece+shoes) combos within the occasion's formality."""
    lo, hi = OCCASION_FORMALITY.get(occasion, (1, 5))
    fits = [p for p in pieces if p.formality is None or lo <= p.formality <= hi]
    by_slot = {slot: [p for p in fits if p.slot == slot] for slot in ("top", "bottom", "shoes", "one_piece")}

    combos: list[list[Piece]] = [
        [t, b, s] for t, b, s in itertools.product(by_slot["top"], by_slot["bottom"], by_slot["shoes"])
    ]
    combos += [[o, s] for o, s in itertools.product(by_slot["one_piece"], by_slot["shoes"])]
    combos.sort(key=_colour_score, reverse=True)
    return combos[:limit]


NEUTRALS = {"black", "white", "grey", "navy", "beige", "brown", "olive"}


def _colour_score(combo: list[Piece]) -> int:
    """Crude harmony: neutrals pair with anything; more than one loud colour loses points."""
    loud = {c for p in combo for c in p.colors if c not in NEUTRALS}
    return 2 - max(0, len(loud) - 1)


class _Pick(BaseModel):
    candidate: int
    reason: str


class _Picks(BaseModel):
    outfits: list[_Pick]


SYSTEM = (
    "You are FashRobe, a friendly personal stylist. You choose outfits only from the numbered "
    "candidates you are given, never inventing clothes. Reasons are one short sentence about why "
    "the outfit suits the occasion and weather. Never comment negatively on the user's body."
)


async def pick_outfits(
    combos: list[list[Piece]], occasion: str, temperature_c: float | None = None, n: int = 3
) -> list[tuple[list[Piece], str]]:
    if not combos:
        return []
    lines = [
        f"{i}: " + "; ".join(f"{p.category} ({', '.join(p.colors) or 'colour unknown'})" for p in combo)
        for i, combo in enumerate(combos)
    ]
    weather = f"It will be about {temperature_c:.0f}°C. " if temperature_c is not None else ""
    prompt = f"Occasion: {occasion}. {weather}Pick the best {n} distinct outfits.\n\n" + "\n".join(lines)

    client = AsyncAnthropic(api_key=get_settings().anthropic_api_key)
    response = await client.beta.messages.parse(
        model=get_settings().claude_model,
        max_tokens=2000,
        output_config={"effort": "low"},
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        system=SYSTEM,
        messages=[{"role": "user", "content": prompt}],
        output_format=_Picks,
    )
    if response.stop_reason == "refusal" or response.parsed_output is None:
        # Fall back to the rule-based order rather than failing the request.
        return [(combo, "A balanced pick for this occasion.") for combo in combos[:n]]

    picks = [p for p in response.parsed_output.outfits if 0 <= p.candidate < len(combos)]
    return [(combos[p.candidate], p.reason) for p in picks[:n]]

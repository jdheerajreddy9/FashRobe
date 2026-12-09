import uuid

from app.ai.stylist import Piece, candidates


def piece(category: str, slot: str, colors=("black",), formality=3) -> Piece:
    return Piece(uuid.uuid4(), category, slot, tuple(colors), formality)


def test_candidates_cover_top_bottom_shoes_and_one_pieces():
    pieces = [
        piece("shirt", "top"),
        piece("chinos", "bottom", ("beige",)),
        piece("loafers", "shoes", ("brown",)),
        piece("dress", "one_piece", ("navy",)),
    ]
    combos = candidates(pieces, "office")
    slots = sorted(tuple(sorted(p.slot for p in c)) for c in combos)
    assert slots == [("bottom", "shoes", "top"), ("one_piece", "shoes")]


def test_formality_filter_excludes_gym_wear_from_weddings():
    pieces = [
        piece("hoodie", "top", formality=1),
        piece("shirt", "top", formality=5),
        piece("trousers", "bottom", formality=5),
        piece("heels", "shoes", formality=4),
    ]
    combos = candidates(pieces, "wedding")
    assert all(p.category != "hoodie" for c in combos for p in c)
    assert len(combos) == 1


def test_neutral_outfits_rank_above_clashing_ones():
    pieces = [
        piece("t-shirt", "top", ("red",), 2),
        piece("t-shirt", "top", ("white",), 2),
        piece("shorts", "bottom", ("green",), 2),
        piece("sneakers", "shoes", ("white",), 2),
    ]
    best = candidates(pieces, "casual")[0]
    assert "white" in best[0].colors

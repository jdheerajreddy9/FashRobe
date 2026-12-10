import io

from PIL import Image

from app.ai.tagger import dominant_colors, tag


def png(color, size=(40, 40), transparent_border=True) -> bytes:
    img = Image.new("RGBA", size, (*color, 255))
    if transparent_border:
        for x in range(size[0]):
            img.putpixel((x, 0), (255, 0, 0, 0))  # transparent red must be ignored
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def test_navy_garment_named_navy():
    assert dominant_colors(png((32, 42, 78))) == ["navy"]


def test_segmenter_label_sets_category_and_slot():
    t = tag(png((240, 240, 240)), hint="sneakers")
    assert (t.category, t.slot, t.colors) == ("sneakers", "shoes", ["white"])

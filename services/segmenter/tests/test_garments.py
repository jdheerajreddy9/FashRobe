import io

import numpy as np
from PIL import Image

from garments import Detection, cutout, merge


def det(label, score, x0, y0, x1, y1, size=100):
    mask = np.zeros((size, size), bool)
    mask[y0:y1, x0:x1] = True
    return Detection(label, score, mask, (x0, y0, x1, y1))


def test_overlapping_prompts_keep_highest_score():
    shirt = det("shirt", 0.9, 10, 10, 50, 50)
    tee = det("t-shirt", 0.7, 12, 12, 50, 50)
    jeans = det("jeans", 0.8, 10, 55, 50, 95)
    kept = merge([tee, shirt, jeans])
    assert [d.label for d in kept] == ["shirt", "jeans"]


def test_tiny_specks_dropped():
    assert merge([det("belt", 0.9, 0, 0, 2, 2)]) == []


def test_cutout_is_cropped_with_transparent_background():
    photo = Image.new("RGB", (100, 100), "red")
    png = cutout(photo, det("shirt", 0.9, 20, 20, 60, 60), pad=0)
    out = Image.open(io.BytesIO(png))
    assert out.mode == "RGBA" and out.size == (40, 40)
    assert out.getpixel((5, 5))[3] == 255

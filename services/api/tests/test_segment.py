import base64

import httpx
import pytest

from app.ai import segment as seg
from app.config import get_settings


@pytest.fixture
def configured(monkeypatch):
    monkeypatch.setenv("SEGMENTATION_URL", "https://seg.example/segment")
    monkeypatch.setenv("SEGMENTATION_TOKEN", "id.secret")
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


def _mock(monkeypatch, handler):
    real = httpx.AsyncClient
    monkeypatch.setattr(seg.httpx, "AsyncClient", lambda **kw: real(transport=httpx.MockTransport(handler), **kw))


async def test_unconfigured_returns_whole_photo():
    get_settings.cache_clear()
    out = await seg.segment(b"photo")
    assert [(g.label, g.png) for g in out] == [("unknown", b"photo")]


async def test_calls_segmenter_with_proxy_token(configured, monkeypatch):
    def handler(req: httpx.Request):
        assert req.headers["Authorization"] == "Bearer id.secret"
        return httpx.Response(
            200, json=[{"label": "jeans", "score": 0.91, "png_b64": base64.b64encode(b"png").decode()}]
        )

    _mock(monkeypatch, handler)
    out = await seg.segment(b"photo")
    assert [(g.label, g.png) for g in out] == [("jeans", b"png")]


async def test_nothing_found_keeps_photo(configured, monkeypatch):
    _mock(monkeypatch, lambda req: httpx.Response(200, json=[]))
    out = await seg.segment(b"photo")
    assert out[0].png == b"photo"

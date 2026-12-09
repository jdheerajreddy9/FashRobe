from app.main import app


def test_routes_registered():
    paths = set(app.openapi()["paths"])
    assert {"/health", "/v1/items", "/v1/scans", "/v1/stylist/outfits", "/v1/deals"} <= paths

from app.deals.retailers import retailers_for


def test_budget_shoes_exclude_mid_tier():
    keys = {r.key for r in retailers_for("shoes", max_tier="budget")}
    assert "abercrombie" not in keys
    assert {"hm", "old_navy"} <= keys

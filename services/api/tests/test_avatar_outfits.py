import uuid


async def test_avatar_look_round_trip(client):
    await client.get("/v1/me")  # creates the dev user
    look = {"body_shape": "curvy", "skin_tone": "#8D5524", "hair": "bun", "hair_color": "#111111"}
    assert (await client.put("/v1/avatar", json=look)).json() == look
    assert (await client.get("/v1/avatar")).json() == look


async def test_avatar_rejects_bad_colour(client):
    r = await client.put("/v1/avatar", json={"skin_tone": "red"})
    assert r.status_code == 422


async def test_save_list_delete_outfit(client, make_item):
    await client.get("/v1/me")
    top, bottom = await make_item("shirt", "top"), await make_item("jeans", "bottom")
    r = await client.post("/v1/outfits", json={"name": "Friday", "item_ids": [str(top), str(bottom)]})
    assert r.status_code == 201
    outfit = r.json()
    assert outfit["id"] in [o["id"] for o in (await client.get("/v1/outfits")).json()]
    assert (await client.delete(f"/v1/outfits/{outfit['id']}")).status_code == 204


async def test_outfit_cannot_use_unknown_items(client):
    await client.get("/v1/me")
    r = await client.post("/v1/outfits", json={"item_ids": [str(uuid.uuid4())]})
    assert r.status_code == 422

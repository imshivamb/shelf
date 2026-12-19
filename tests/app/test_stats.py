"""Stats routes, end to end."""

from tests.app.helpers import new_collection, new_item


def test_my_stats(client, alice) -> None:
    cid = new_collection(client, alice)
    read = new_item(client, alice, cid, word_count=460)
    new_item(client, alice, cid, url="https://a.com/2")
    client.post(f"/items/{read['id']}/read", headers=alice)
    client.post(f"/items/{read['id']}/tags", json={"name": "ops"}, headers=alice)
    assert client.get("/stats/me", headers=alice).json() == {
        "saved": 2,
        "read": 1,
        "unread": 1,
        "minutes_read": 2,
        "top_tags": ["ops"],
    }


def test_digest_preview_lists_recent_unread(client, alice) -> None:
    cid = new_collection(client, alice)
    new_item(client, alice, cid, title="Fresh read", url="https://a.com/fresh")
    resp = client.get("/stats/digest-preview", headers=alice)
    assert resp.headers["content-type"].startswith("text/html")
    assert '<a href="https://a.com/fresh">Fresh read</a>' in resp.text

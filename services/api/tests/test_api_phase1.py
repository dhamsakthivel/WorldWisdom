from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_has_published_kurals():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["published_passages"] == 1330


def test_feed_and_study_and_bookmark_flow():
    feed = client.get("/v1/feed", params={"mode": "sequential", "limit": 3})
    assert feed.status_code == 200
    items = feed.json()["items"]
    assert len(items) == 3
    first = items[0]
    assert first["original_text"]
    assert first["translation"]["translator"] == "G. U. Pope"
    study = client.get(f"/v1/passages/{first['id']}/study")
    assert study.status_code == 200
    section_ids = [section["id"] for section in study.json()["sections"]]
    assert "original" in section_ids
    assert "translation" in section_ids
    kural17 = client.get("/v1/passages/tk.0017").json()
    assert kural17["headline"] == "Even the ocean depends on rain."
    assert "mighty ocean" in kural17["simple_meaning"]["body"]
    assert kural17["visual_status"] == "approved_pilot"
    assert kural17["original_text"].startswith("நெடுங்கடலும்")
    session = client.post("/v1/guest/session").json()
    headers = {"Authorization": f"Bearer {session['token']}"}
    saved = client.post("/v1/bookmarks", json={"passage_id": first["id"]}, headers=headers)
    assert saved.status_code == 200
    listed = client.get("/v1/bookmarks", headers=headers)
    assert listed.json()["items"][0]["id"] == first["id"]
    share = client.get(f"/v1/share/{first['id']}")
    assert share.status_code == 200
    assert first["stable_ref"] in share.json()["title"]


def test_personalized_feed_prefers_selected_topics():
    response = client.get("/v1/feed", params={"mode": "personalized", "interests": "interest.calm", "limit": 3, "lang": "en"})
    assert response.status_code == 200
    items = response.json()["items"]
    assert items
    assert items[0]["id"] in {"tk.0156", "tk.0161", "tk.0291", "tk.0311", "tk.0034"}
    assert items[0]["headline"]


def test_unpublished_catalog_works_have_no_passages():
    works = client.get("/v1/works").json()["items"]
    gita = next(item for item in works if item["slug"] == "bhagavad-gita")
    assert gita["available"] is False
    chapters = client.get("/v1/works/work.bhagavad-gita/chapters")
    assert chapters.status_code == 200
    assert chapters.json()["items"] == []


def test_admin_requires_token():
    denied = client.get("/admin/overview")
    assert denied.status_code == 403
    from app.config import get_settings

    ok = client.get("/admin/overview", headers={"X-Admin-Token": get_settings().admin_bootstrap_token})
    assert ok.status_code == 200
    assert ok.json()["published_passages"] == 1330

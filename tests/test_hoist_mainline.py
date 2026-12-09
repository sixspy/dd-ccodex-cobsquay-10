from fastapi.testclient import TestClient

from cobsquay.app import create_app


def _token(client: TestClient) -> str:
    res = client.post("/api/auth/login", json={"username": "quay01", "password": "quay01"})
    return res.json()["token"]


def test_feed_sandbox_formal():
    client = TestClient(create_app())
    headers = {"Authorization": f"Bearer {_token(client)}"}
    feed = client.post(
        "/api/hoist/feed",
        headers=headers,
        json={"berth_id": 1, "hoist_label": "T-HOIST", "payload": "mainline-test-payload"},
    )
    assert feed.status_code == 200
    body = feed.json()
    assert body["ok"] is True
    fid = body["feed_id"]
    sb = client.post(
        "/api/hoist/sandbox",
        headers=headers,
        json={"frame_hex": body["stuffed_hex"], "feed_id": fid},
    )
    assert sb.json()["decode_ok"] is True
    formal = client.post(
        "/api/hoist/formal",
        headers=headers,
        json={"feed_id": fid, "frame_version_id": 1},
    )
    assert formal.json()["ok"] is True
    listed = client.get("/api/hoist/formal", headers=headers)
    assert any(row["hoist_label"] == "T-HOIST" for row in listed.json()["items"])
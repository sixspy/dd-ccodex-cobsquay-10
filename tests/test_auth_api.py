from fastapi.testclient import TestClient

from cobsquay.app import create_app


def test_login_and_me():
    client = TestClient(create_app())
    bad = client.post("/api/auth/login", json={"username": "x", "password": "y"})
    assert bad.status_code == 401
    ok = client.post("/api/auth/login", json={"username": "quay01", "password": "quay01"})
    assert ok.status_code == 200
    token = ok.json()["token"]
    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["username"] == "quay01"
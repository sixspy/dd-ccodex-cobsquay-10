from fastapi.testclient import TestClient

from cobsquay.app import create_app
from cobsquay.lineperf.budget_rules import budget_for_lane
from cobsquay.stuffing.protocol_notes import constants_doc


def test_budget_lane():
    assert budget_for_lane("北岸干线") == 128_000.0


def test_constants_doc():
    doc = constants_doc()
    assert any(row["name"] == "END" for row in doc)


def test_berth_catalog_api():
    client = TestClient(create_app())
    login = client.post("/api/auth/login", json={"username": "quay01", "password": "quay01"})
    headers = {"Authorization": "Bearer " + login.json()["token"]}
    res = client.get("/api/berth/catalog", headers=headers)
    assert res.status_code == 200
    assert len(res.json()["berths"]) >= 4
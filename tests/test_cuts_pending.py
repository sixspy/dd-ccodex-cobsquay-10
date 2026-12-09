import pytest
from fastapi.testclient import TestClient

from cobsquay.app import create_app
from cobsquay.cut_registry import CUT_HANDLERS, run_cut


# 刀10 已实现甲路径（长度谎报拒跳），不再返回 pending；其余十四刀仍为空桩。
PENDING_CUTS = [i for i in range(1, 16) if i != 10]


@pytest.mark.parametrize("cut_id", PENDING_CUTS)
def test_cut_handler_pending(cut_id):
    assert cut_id in CUT_HANDLERS
    res = run_cut(cut_id, {"probe": True})
    assert res["status"] == "pending"
    assert res["writes_formal"] is False


def test_cut_api_other_cut_still_pending():
    client = TestClient(create_app())
    login = client.post("/api/auth/login", json={"username": "quay01", "password": "quay01"})
    headers = {"Authorization": "Bearer " + login.json()["token"]}
    res = client.post("/api/cuts/7/probe", headers=headers, json={})
    assert res.json()["status"] == "pending"

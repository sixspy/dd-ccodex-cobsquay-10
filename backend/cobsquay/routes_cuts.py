from __future__ import annotations

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from cobsquay import cut_registry
from cobsquay.routes_auth import require_user

router = APIRouter(prefix="/api/cuts", tags=["cuts"])


class CutProbeBody(BaseModel):
    note: str | None = None
    frame_hex: str | None = None
    # 刀10 复现样本 QY-LEN-LIE-10：已知游标刻度与谎报声明长度。
    cursor: int | None = None
    declared_len: int | None = None


@router.get("/")
def list_all(_user=Depends(require_user)):
    return {"items": cut_registry.list_cuts()}


@router.post("/{cut_id}/probe")
def probe_cut(cut_id: int, body: CutProbeBody | None = None, _user=Depends(require_user)):
    payload = body.model_dump() if body else None
    return cut_registry.run_cut(cut_id, payload)
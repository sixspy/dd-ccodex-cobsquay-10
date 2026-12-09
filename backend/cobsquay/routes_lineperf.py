from __future__ import annotations

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from cobsquay.lineperf.service import LinePerfService
from cobsquay.routes_auth import require_user

router = APIRouter(prefix="/api/lineperf", tags=["lineperf"])
_svc = LinePerfService()


class SampleBody(BaseModel):
    berth_id: int
    bps: float
    budget_bps: float | None = None


@router.get("/board")
def board(berth_id: int | None = None, _user=Depends(require_user)):
    return _svc.board(berth_id)


@router.post("/sample")
def sample(body: SampleBody, _user=Depends(require_user)):
    return _svc.record_sample(
        berth_id=body.berth_id,
        bps=body.bps,
        budget_bps=body.budget_bps,
    )
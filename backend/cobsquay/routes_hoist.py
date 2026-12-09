from __future__ import annotations

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from cobsquay.berth.service import list_berths
from cobsquay.hoist.service import HoistService
from cobsquay.routes_auth import require_user

router = APIRouter(prefix="/api/hoist", tags=["hoist"])
_svc = HoistService()


class FeedBody(BaseModel):
    berth_id: int
    hoist_label: str = Field(min_length=1, max_length=64)
    payload: str
    declared_len: int | None = None


class SandboxBody(BaseModel):
    frame_hex: str
    feed_id: int | None = None
    declared_len: int | None = None


class FormalBody(BaseModel):
    feed_id: int
    frame_version_id: int = 1


@router.get("/berths")
def berths(_user=Depends(require_user)):
    return {"items": list_berths()}


@router.get("/feeds")
def feeds(_user=Depends(require_user)):
    return {"items": _svc.list_feeds()}


@router.post("/feed")
def feed(body: FeedBody, user=Depends(require_user)):
    result = _svc.feed_telemetry(
        berth_id=body.berth_id,
        hoist_label=body.hoist_label,
        payload_raw=body.payload,
        actor=user["username"],
        declared_len=body.declared_len,
    )
    return result


@router.get("/cursor")
def cursor_status(_user=Depends(require_user)):
    return _svc.cursor_status()


@router.post("/cursor/reset")
def cursor_reset(_user=Depends(require_user)):
    return _svc.reset_cursor()


@router.post("/sandbox")
def sandbox(body: SandboxBody, _user=Depends(require_user)):
    return _svc.sandbox_decode(
        frame_hex=body.frame_hex,
        feed_id=body.feed_id,
        declared_len=body.declared_len,
    )


@router.post("/formal")
def formal(body: FormalBody, user=Depends(require_user)):
    return _svc.commit_formal(
        feed_id=body.feed_id,
        frame_version_id=body.frame_version_id,
        actor=user["username"],
    )


@router.get("/formal")
def formal_list(berth_id: int | None = None, _user=Depends(require_user)):
    return {"items": _svc.list_formal(berth_id)}
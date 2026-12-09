from __future__ import annotations

from fastapi import APIRouter, Depends

from cobsquay.berth.lane_catalog import all_lanes
from cobsquay.berth.service import list_berths
from cobsquay.lineperf.budget_rules import budget_for_lane
from cobsquay.refuse.reason_catalog import list_reasons
from cobsquay.routes_auth import require_user
from cobsquay.stuffing.diagnostics import analyze_frame, human_summary

router = APIRouter(prefix="/api/berth", tags=["berth"])


@router.get("/lanes")
def lanes(_user=Depends(require_user)):
    return {"items": all_lanes()}


@router.get("/catalog")
def catalog(_user=Depends(require_user)):
    berths = list_berths()
    for b in berths:
        b["budget_bps"] = budget_for_lane(b["lane"])
    return {"berths": berths, "refuse_reasons": list_reasons()}


@router.post("/diagnose")
def diagnose_frame(body: dict, _user=Depends(require_user)):
    hexs = (body.get("frame_hex") or "").replace(" ", "")
    try:
        frame = bytes.fromhex(hexs)
    except ValueError:
        return {"ok": False, "error": "bad_hex"}
    stats = analyze_frame(frame)
    return {"ok": True, "stats": stats, "summary": human_summary(stats)}
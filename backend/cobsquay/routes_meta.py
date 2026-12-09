from __future__ import annotations

from fastapi import APIRouter

from cobsquay import db, seed

router = APIRouter(prefix="/api/meta", tags=["meta"])


@router.get("/health")
def health():
    return {"status": "ok", "service": "cobsquay", "db": db.db_path()}


@router.post("/seed")
def run_seed():
    return seed.run_seed(force=False)
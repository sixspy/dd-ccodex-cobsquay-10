"""FastAPI 入口：托管 Vue3 CDN 单页与 API。"""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from cobsquay import db, seed
from cobsquay.routes_berth import router as berth_router
from cobsquay.routes_auth import router as auth_router
from cobsquay.routes_cuts import router as cuts_router
from cobsquay.routes_hoist import router as hoist_router
from cobsquay.routes_lineperf import router as lineperf_router
from cobsquay.routes_meta import router as meta_router
from cobsquay.routes_refuse import router as refuse_router

ROOT = Path(__file__).resolve().parents[2]
STATIC = ROOT / "static"


def create_app() -> FastAPI:
    app = FastAPI(title="cobsquay", description="港口吊具遥测 · COBS/SLIP 填充帧")
    app.include_router(meta_router)
    app.include_router(auth_router)
    app.include_router(berth_router)
    app.include_router(hoist_router)
    app.include_router(refuse_router)
    app.include_router(lineperf_router)
    app.include_router(cuts_router)

    app.mount("/assets", StaticFiles(directory=STATIC), name="assets")

    @app.on_event("startup")
    def _startup():
        db.migrate()
        seed.run_seed(force=False)

    @app.get("/")
    def index():
        return FileResponse(STATIC / "index.html")

    return app


app = create_app()
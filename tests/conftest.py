import os
from pathlib import Path

import pytest

TEST_DB = Path(__file__).resolve().parent / "_test_cobsquay.sqlite"


@pytest.fixture(autouse=True)
def _isolate_db(monkeypatch):
    if TEST_DB.exists():
        TEST_DB.unlink()
    monkeypatch.setenv("COBSQUAY_DB", str(TEST_DB))
    monkeypatch.setenv("COBSQUAY_SESSION_SECRET", "test-secret")
    from cobsquay import db, seed

    db.migrate()
    seed.run_seed(force=True)
    yield
    if TEST_DB.exists():
        TEST_DB.unlink()
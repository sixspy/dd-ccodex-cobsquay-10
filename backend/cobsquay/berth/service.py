"""泊位与岸线车道查询。"""

from __future__ import annotations

from typing import Any

from cobsquay import db


def list_berths() -> list[dict[str, Any]]:
    with db.transaction() as conn:
        rows = conn.execute(
            "SELECT id, code, name, lane FROM berths ORDER BY code"
        ).fetchall()
    return [dict(r) for r in rows]


class BerthService:
    def __init__(self, conn=None):
        self._conn = conn

    def get(self, berth_id: int) -> dict[str, Any] | None:
        if self._conn:
            row = self._conn.execute(
                "SELECT id, code, name, lane FROM berths WHERE id = ?", (berth_id,)
            ).fetchone()
            return dict(row) if row else None
        with db.transaction() as conn:
            return BerthService(conn).get(berth_id)

    def next_sequence(self, berth_id: int) -> int:
        conn = self._conn or db.connect()
        own = self._conn is None
        try:
            row = conn.execute(
                "SELECT COALESCE(MAX(sequence_no), 0) + 1 AS n FROM formal_hoist_entries WHERE berth_id = ?",
                (berth_id,),
            ).fetchone()
            return int(row["n"])
        finally:
            if own:
                conn.close()

    def audit(self, action: str, detail: str, actor: str) -> None:
        conn = self._conn or db.connect()
        own = self._conn is None
        try:
            conn.execute(
                "INSERT INTO hoist_audit (action, detail, actor) VALUES (?, ?, ?)",
                (action, detail, actor),
            )
            if own:
                conn.commit()
        finally:
            if own:
                conn.close()
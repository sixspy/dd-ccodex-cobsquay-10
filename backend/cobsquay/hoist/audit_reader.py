"""吊次审计日志只读查询。"""

from __future__ import annotations

from typing import Any

from cobsquay import db


def recent(limit: int = 80) -> list[dict[str, Any]]:
    with db.transaction() as conn:
        rows = conn.execute(
            """
            SELECT id, action, detail, actor, created_at
            FROM hoist_audit ORDER BY id DESC LIMIT ?
            """,
            (limit,),
        ).fetchall()
    return [dict(r) for r in rows]


def filter_by_action(action: str, limit: int = 50) -> list[dict[str, Any]]:
    with db.transaction() as conn:
        rows = conn.execute(
            """
            SELECT id, action, detail, actor, created_at
            FROM hoist_audit WHERE action = ? ORDER BY id DESC LIMIT ?
            """,
            (action, limit),
        ).fetchall()
    return [dict(r) for r in rows]


def summarize() -> dict[str, Any]:
    with db.transaction() as conn:
        total = conn.execute("SELECT COUNT(*) FROM hoist_audit").fetchone()[0]
        by_action = conn.execute(
            "SELECT action, COUNT(*) AS c FROM hoist_audit GROUP BY action ORDER BY c DESC"
        ).fetchall()
    return {"total": total, "by_action": [dict(r) for r in by_action]}
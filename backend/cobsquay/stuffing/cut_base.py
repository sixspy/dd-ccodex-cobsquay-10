"""十五刀空桩公共响应体。"""

from __future__ import annotations

from typing import Any


def pending_response(cut_id: int, title: str, detail: str | None = None) -> dict[str, Any]:
    body: dict[str, Any] = {
        "status": "pending",
        "cut_id": cut_id,
        "title": title,
        "writes_formal": False,
    }
    if detail:
        body["detail"] = detail
    return body
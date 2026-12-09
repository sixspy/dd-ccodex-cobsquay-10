"""刀10 · 填充长度谎称禁跳游标（甲路径）。

甲路径语义（当班定档，禁止改口/甲乙并用）：
长度一旦谎报，游标必须停在合法刻度内，正式吊次册零增；谎报帧登记拒帧廊。
本处理器复用 ``stuffing.len_lie`` 的有界游标裁决，是该刀在 /api/cuts 上的探测面，
与主链路（投喂/沙箱/正式册）共用同一套判定，保证多面对源一致、无假绿。
"""

from __future__ import annotations

from typing import Any

from cobsquay import db
from cobsquay.stuffing.cut_base import pending_response
from cobsquay.stuffing.len_lie import (
    LEN_LIE_REASON,
    SANDBOX_CAPACITY,
    SandboxCursor,
    evaluate_len,
)

CUT_ID = 10
TITLE = "填充长度谎称"


def handle(payload: dict | None = None) -> dict[str, Any]:
    payload = payload or {}

    # 复现样本 QY-LEN-LIE-10：所报长度比沙箱剩余填充更长，跳前游标刻度已知。
    explicit_cursor = payload.get("cursor")
    declared_len = payload.get("declared_len")
    frame_hex = (payload.get("frame_hex") or "").replace(" ", "")

    # 游标刻度：显式入参优先（已知刻度上做裁决），否则读持久化游标。
    if explicit_cursor is not None:
        base_cursor = int(explicit_cursor)
    else:
        base_cursor = SandboxCursor().get()

    # 无显式长度时，用一个必然越过剩余容量的谎报长度演示拒跳。
    if declared_len is None:
        declared_len = SANDBOX_CAPACITY - base_cursor + 1

    verdict = evaluate_len(declared_len=declared_len, cursor=base_cursor)

    if verdict.accepted:
        # 合法声明：在持久化游标上推进，并明确不写正式吊次册（探测面）。
        if explicit_cursor is None:
            verdict = SandboxCursor().admit(verdict.declared_len)
        return {
            "status": "ok",
            "cut_id": CUT_ID,
            "title": TITLE,
            "writes_formal": False,
            "detail": "声明长度合法，游标推进至合法刻度",
            "verdict": verdict.to_dict(),
        }

    # 谎报：拒跳。登记拒帧廊（甲路径无草稿/挂起态），正式册零增。
    with db.transaction() as conn:
        conn.execute(
            """
            INSERT INTO refuse_frames (source, frame_hex, reason_code, reason_text)
            VALUES (?, ?, ?, ?)
            """,
            (
                "cut10",
                frame_hex,
                verdict.reason or LEN_LIE_REASON,
                (
                    f"刀10填充长度谎报: 声明{verdict.declared_len} "
                    f"剩余{verdict.remaining} 游标{verdict.cursor_before}停跳"
                ),
            ),
        )
    return {
        "status": "refused",
        "cut_id": CUT_ID,
        "title": TITLE,
        "writes_formal": False,
        "detail": "声明长度越过沙箱剩余容量，游标停在合法刻度，正式吊次册零增",
        "verdict": verdict.to_dict(),
    }

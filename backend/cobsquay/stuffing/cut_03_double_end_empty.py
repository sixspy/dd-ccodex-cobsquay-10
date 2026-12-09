"""刀3 · 双 END 空帧禁计有效吊次。"""

from cobsquay.stuffing.cut_base import pending_response

CUT_ID = 3
TITLE = "双END空帧"


def handle(payload: dict | None = None) -> dict:
    return pending_response(CUT_ID, TITLE, "连续 END 之间无载荷不计吊次")
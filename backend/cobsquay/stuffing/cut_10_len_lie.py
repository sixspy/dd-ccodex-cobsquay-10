"""刀10 · 填充长度谎称禁跳游标。"""

from cobsquay.stuffing.cut_base import pending_response

CUT_ID = 10
TITLE = "填充长度谎称"


def handle(payload: dict | None = None) -> dict:
    return pending_response(CUT_ID, TITLE, "声明长度与实际游标不一致则 pending")
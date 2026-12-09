"""刀4 · 填充回绕声称禁并入确认窗。"""

from cobsquay.stuffing.cut_base import pending_response

CUT_ID = 4
TITLE = "填充回绕"


def handle(payload: dict | None = None) -> dict:
    return pending_response(CUT_ID, TITLE, "回绕长度与缓冲声明不一致时 pending")
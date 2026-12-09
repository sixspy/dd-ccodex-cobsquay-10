"""刀7 · 帧尾垃圾禁并入正式册。"""

from cobsquay.stuffing.cut_base import pending_response

CUT_ID = 7
TITLE = "帧尾垃圾"


def handle(payload: dict | None = None) -> dict:
    return pending_response(CUT_ID, TITLE, "闭合 END 后仍有字节则不入册")
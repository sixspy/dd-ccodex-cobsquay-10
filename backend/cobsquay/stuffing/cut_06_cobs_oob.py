"""刀6 · COBS 码点越界禁解析。"""

from cobsquay.stuffing.cut_base import pending_response

CUT_ID = 6
TITLE = "COBS码点越界"


def handle(payload: dict | None = None) -> dict:
    return pending_response(CUT_ID, TITLE, "距离码超出 1..254 时拒解析")
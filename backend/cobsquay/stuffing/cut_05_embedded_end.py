"""刀5 · 载荷内嵌 END 未转义禁吞并。"""

from cobsquay.stuffing.cut_base import pending_response

CUT_ID = 5
TITLE = "内嵌END未转义"


def handle(payload: dict | None = None) -> dict:
    return pending_response(CUT_ID, TITLE, "载荷内裸 END 须先 SLIP 转义")
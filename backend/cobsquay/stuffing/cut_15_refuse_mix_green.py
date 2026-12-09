"""刀15 · 拒帧廊与正式册混读禁假绿。"""

from cobsquay.stuffing.cut_base import pending_response

CUT_ID = 15
TITLE = "拒帧廊混读假绿"


def handle(payload: dict | None = None) -> dict:
    return pending_response(CUT_ID, TITLE, "混读拒帧与正式册不得显示假绿")
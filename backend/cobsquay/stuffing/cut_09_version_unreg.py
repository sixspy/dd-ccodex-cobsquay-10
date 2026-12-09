"""刀9 · 版本魔数未登记禁升册。"""

from cobsquay.stuffing.cut_base import pending_response

CUT_ID = 9
TITLE = "版本未登记"


def handle(payload: dict | None = None) -> dict:
    return pending_response(CUT_ID, TITLE, "魔数未在 cut_registry 登记则不升正式册")
"""刀12 · 双沙箱同缓冲争用禁双成正式。"""

from cobsquay.stuffing.cut_base import pending_response

CUT_ID = 12
TITLE = "双沙箱争用"


def handle(payload: dict | None = None) -> dict:
    return pending_response(CUT_ID, TITLE, "同一缓冲被两路沙箱占用时不双成正式")
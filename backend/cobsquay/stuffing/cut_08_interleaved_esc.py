"""刀8 · 交错 ESC 序列禁双写正式区。"""

from cobsquay.stuffing.cut_base import pending_response

CUT_ID = 8
TITLE = "交错ESC双写"


def handle(payload: dict | None = None) -> dict:
    return pending_response(CUT_ID, TITLE, "双路 ESC 序列冲突时不双写")
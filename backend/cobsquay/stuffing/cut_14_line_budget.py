"""刀14 · 线速预算越阈禁标齐套绿。"""

from cobsquay.stuffing.cut_base import pending_response

CUT_ID = 14
TITLE = "线速预算越阈齐套绿"


def handle(payload: dict | None = None) -> dict:
    return pending_response(CUT_ID, TITLE, "线速超预算不得标齐套绿")
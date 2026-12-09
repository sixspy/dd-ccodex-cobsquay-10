"""刀2 · ESC 半截禁推进填充游标。"""

from cobsquay.stuffing.cut_base import pending_response

CUT_ID = 2
TITLE = "ESC半截"


def handle(payload: dict | None = None) -> dict:
    return pending_response(CUT_ID, TITLE, "流在 ESC 后截断时游标不推进")
"""刀11 · 流式断在 ESC 边界禁半转义入册。"""

from cobsquay.stuffing.cut_base import pending_response

CUT_ID = 11
TITLE = "断在ESC边界"


def handle(payload: dict | None = None) -> dict:
    return pending_response(CUT_ID, TITLE, "断点在 ESC 与后继字节之间则不半写入册")
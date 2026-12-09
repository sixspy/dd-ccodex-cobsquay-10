"""刀1 · END 字节缺失禁出正式吊次。"""

from cobsquay.stuffing.cut_base import pending_response

CUT_ID = 1
TITLE = "END缺失"


def handle(payload: dict | None = None) -> dict:
    return pending_response(CUT_ID, TITLE, "帧首尾 END 未齐时仅返回 pending，不写正式吊次册")
"""十五刀注册表：挂载 POST，默认 pending。"""

from __future__ import annotations

from typing import Any, Callable

from cobsquay.stuffing import cut_01_end_missing
from cobsquay.stuffing import cut_02_esc_half
from cobsquay.stuffing import cut_03_double_end_empty
from cobsquay.stuffing import cut_04_stuff_wrap
from cobsquay.stuffing import cut_05_embedded_end
from cobsquay.stuffing import cut_06_cobs_oob
from cobsquay.stuffing import cut_07_tail_garbage
from cobsquay.stuffing import cut_08_interleaved_esc
from cobsquay.stuffing import cut_09_version_unreg
from cobsquay.stuffing import cut_10_len_lie
from cobsquay.stuffing import cut_11_esc_boundary
from cobsquay.stuffing import cut_12_sandbox_race
from cobsquay.stuffing import cut_13_log_halfwrite
from cobsquay.stuffing import cut_14_line_budget
from cobsquay.stuffing import cut_15_refuse_mix_green

CutHandler = Callable[[dict | None], dict[str, Any]]

CUT_HANDLERS: dict[int, CutHandler] = {
    1: cut_01_end_missing.handle,
    2: cut_02_esc_half.handle,
    3: cut_03_double_end_empty.handle,
    4: cut_04_stuff_wrap.handle,
    5: cut_05_embedded_end.handle,
    6: cut_06_cobs_oob.handle,
    7: cut_07_tail_garbage.handle,
    8: cut_08_interleaved_esc.handle,
    9: cut_09_version_unreg.handle,
    10: cut_10_len_lie.handle,
    11: cut_11_esc_boundary.handle,
    12: cut_12_sandbox_race.handle,
    13: cut_13_log_halfwrite.handle,
    14: cut_14_line_budget.handle,
    15: cut_15_refuse_mix_green.handle,
}

CUT_TITLES: dict[int, str] = {
    1: "END缺失",
    2: "ESC半截",
    3: "双END空帧",
    4: "填充回绕",
    5: "内嵌END未转义",
    6: "COBS码点越界",
    7: "帧尾垃圾",
    8: "交错ESC双写",
    9: "版本未登记",
    10: "填充长度谎称",
    11: "断在ESC边界",
    12: "双沙箱争用",
    13: "吊次日志半写恢复",
    14: "线速预算越阈齐套绿",
    15: "拒帧廊混读假绿",
}


def list_cuts() -> list[dict[str, Any]]:
    return [
        {"cut_id": i, "title": CUT_TITLES[i], "endpoint": f"/api/cuts/{i}/probe"}
        for i in sorted(CUT_HANDLERS)
    ]


def run_cut(cut_id: int, payload: dict | None = None) -> dict[str, Any]:
    handler = CUT_HANDLERS.get(cut_id)
    if not handler:
        return {"status": "error", "detail": "unknown_cut"}
    return handler(payload)
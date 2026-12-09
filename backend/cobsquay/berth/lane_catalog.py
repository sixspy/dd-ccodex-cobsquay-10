"""岸线车道文案与配色（只读，供前端元数据接口扩展）。"""

from __future__ import annotations

LANE_META = {
    "北岸干线": {"priority": 1, "tag": "主干", "color": "#38bdf8"},
    "南岸支线": {"priority": 2, "tag": "支线", "color": "#a78bfa"},
    "集装箱深槽": {"priority": 3, "tag": "深槽", "color": "#34d399"},
}


def describe_lane(lane: str) -> dict:
    meta = LANE_META.get(lane, {"priority": 9, "tag": "其他", "color": "#94a3b8"})
    return {"lane": lane, **meta}


def all_lanes() -> list[dict]:
    return [describe_lane(name) for name in LANE_META]
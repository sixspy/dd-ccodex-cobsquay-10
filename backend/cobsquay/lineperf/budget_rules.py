"""线速预算规则：按岸线车道给出缺省预算。"""

from __future__ import annotations

LANE_BUDGET = {
    "北岸干线": 128_000.0,
    "南岸支线": 96_000.0,
    "集装箱深槽": 160_000.0,
}

DEFAULT_BUDGET = 128_000.0


def budget_for_lane(lane: str) -> float:
    return LANE_BUDGET.get(lane, DEFAULT_BUDGET)


def kit_green_allowed(bps: float, budget: float, stable: bool) -> bool:
    if not stable:
        return False
    if bps <= 0:
        return False
    return bps <= budget


def stability_label(bps: float, budget: float) -> str:
    if bps <= budget:
        return "稳定"
    over = ((bps - budget) / budget) * 100.0
    return f"越阈 +{over:.1f}%"
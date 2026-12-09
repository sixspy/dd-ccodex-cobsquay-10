"""线速稳定板：采样、预算与齐套绿标记。"""

from __future__ import annotations

from typing import Any

from cobsquay import db
from cobsquay.lineperf.budget_rules import budget_for_lane, kit_green_allowed, stability_label
from cobsquay.berth.service import BerthService


class LinePerfService:
    DEFAULT_BUDGET = 128_000.0

    def record_sample(
        self,
        *,
        berth_id: int,
        bps: float,
        budget_bps: float | None = None,
    ) -> dict[str, Any]:
        berth = BerthService().get(berth_id)
        lane_budget = budget_for_lane(berth["lane"]) if berth else self.DEFAULT_BUDGET
        budget = budget_bps if budget_bps is not None else lane_budget
        stable = 1 if bps <= budget else 0
        kit_green = 1 if kit_green_allowed(bps, budget, bool(stable)) else 0
        with db.transaction() as conn:
            cur = conn.execute(
                """
                INSERT INTO lineperf_samples (berth_id, bps, budget_bps, stable, kit_green)
                VALUES (?, ?, ?, ?, ?)
                """,
                (berth_id, bps, budget, stable, kit_green),
            )
            sid = cur.lastrowid
        return {
            "id": sid,
            "bps": bps,
            "budget_bps": budget,
            "stable": bool(stable),
            "kit_green": bool(kit_green),
        }

    def board(self, berth_id: int | None = None) -> dict[str, Any]:
        q = """
        SELECT s.id, s.bps, s.budget_bps, s.stable, s.kit_green, s.sampled_at,
               b.code AS berth_code, b.name AS berth_name
        FROM lineperf_samples s
        JOIN berths b ON b.id = s.berth_id
        """
        args: tuple = ()
        if berth_id is not None:
            q += " WHERE s.berth_id = ?"
            args = (berth_id,)
        q += " ORDER BY s.id DESC LIMIT 120"
        with db.transaction() as conn:
            rows = conn.execute(q, args).fetchall()
            agg = conn.execute(
                """
                SELECT AVG(bps) AS avg_bps, MAX(bps) AS peak_bps,
                       SUM(CASE WHEN stable = 0 THEN 1 ELSE 0 END) AS over_count
                FROM lineperf_samples
                """
            ).fetchone()
        samples = [dict(r) for r in rows]
        for s in samples:
            s["stable_label"] = stability_label(float(s["bps"]), float(s["budget_bps"]))
            s["kit_label"] = "齐套绿" if s["kit_green"] and s["stable"] else "未齐套"
        return {
            "samples": samples,
            "aggregate": dict(agg) if agg else {},
        }
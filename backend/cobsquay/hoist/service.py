"""遥测投喂、沙箱试解、正式吊次册写入。"""

from __future__ import annotations

from typing import Any

from cobsquay import db
from cobsquay.berth.service import BerthService
from cobsquay.hoist.pipeline import build_stuffed_frame, parse_payload_input, verify_roundtrip
from cobsquay.stuffing.cobs import cobs_decode
from cobsquay.stuffing.len_lie import (
    LEN_LIE_REASON,
    SANDBOX_CAPACITY,
    SandboxCursor,
    evaluate_len,
)
from cobsquay.stuffing.slip import slip_decode


class HoistService:
    def feed_telemetry(
        self,
        *,
        berth_id: int,
        hoist_label: str,
        payload_raw: str,
        actor: str,
        declared_len: int | None = None,
    ) -> dict[str, Any]:
        payload, perr = parse_payload_input(payload_raw)
        if perr:
            return {"ok": False, "error": perr}
        berth = BerthService().get(berth_id)
        if not berth:
            return {"ok": False, "error": "unknown_berth"}
        built = build_stuffed_frame(payload)
        # 甲路径：投喂条不得把出框谎报显示成正常前进。
        # 声明长度缺省取真实填充帧长；一旦显式谎报即在投喂面拦下并如实标记，
        # 拒绝帧不落 telemetry_feeds、不推进游标、不写正式册。
        claimed = built["stuffed_len"] if declared_len is None else int(declared_len)
        cursor = SandboxCursor().get()
        verdict = evaluate_len(declared_len=claimed, cursor=cursor)
        if not verdict.accepted:
            self._record_len_lie(
                frame_hex=built["stuffed_hex"],
                verdict=verdict,
                source=f"berth:{berth_id}:{hoist_label}",
            )
            return {
                "ok": False,
                "error": verdict.reason or LEN_LIE_REASON,
                "refused": True,
                "length_refused": True,
                "refuse_reason": verdict.reason,
                "declared_len": claimed,
                "stuffed_hex": built["stuffed_hex"],
                "stuffed_len": built["stuffed_len"],
                "cursor": verdict.to_dict(),
                "berth": berth,
            }
        with db.transaction() as conn:
            cur = conn.execute(
                """
                INSERT INTO telemetry_feeds
                (berth_id, hoist_label, raw_hex, payload_preview, stuffed_hex, created_by)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    berth_id,
                    hoist_label,
                    payload.hex(),
                    built["payload_preview"],
                    built["stuffed_hex"],
                    actor,
                ),
            )
            feed_id = cur.lastrowid
            BerthService(conn).audit(
                "feed",
                f"泊位{berth['code']} 吊具{hoist_label} 投喂 feed={feed_id}",
                actor,
            )
        result = {"ok": True, "feed_id": feed_id, **built, "berth": berth}
        result["declared_len"] = claimed
        result["cursor"] = verdict.to_dict()
        return result

    def _record_len_lie(self, *, frame_hex: str, verdict, source: str) -> None:
        """谎报帧登记拒帧廊（甲路径：无草稿、无挂起，直接拒收）。"""
        with db.transaction() as conn:
            conn.execute(
                """
                INSERT INTO refuse_frames (source, frame_hex, reason_code, reason_text)
                VALUES (?, ?, ?, ?)
                """,
                (
                    source,
                    frame_hex,
                    verdict.reason or LEN_LIE_REASON,
                    (
                        f"填充长度谎称: 声明{verdict.declared_len} "
                        f"剩余{verdict.remaining} 游标{verdict.cursor_before}停跳"
                    ),
                ),
            )

    def sandbox_decode(
        self,
        *,
        frame_hex: str,
        feed_id: int | None = None,
        declared_len: int | None = None,
    ) -> dict[str, Any]:
        rt = verify_roundtrip(frame_hex)
        slip_err = None
        cobs_err = None
        frame_len = 0
        try:
            frame = bytes.fromhex(frame_hex.replace(" ", ""))
            frame_len = len(frame)
            inner, slip_err = slip_decode(frame, require_boundaries=True)
            if slip_err is None and inner:
                _, cobs_err = cobs_decode(inner)
        except ValueError:
            slip_err = "bad_hex"
        # 刀10 甲路径：声明长度（缺省取真实帧长）在有界游标上裁决。
        claimed = frame_len if declared_len is None else declared_len
        with db.transaction() as conn:
            verdict = SandboxCursor(conn).admit(claimed)
            conn.execute(
                """
                INSERT INTO sandbox_runs (feed_id, frame_hex, decode_ok, slip_error, cobs_error, notes)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    feed_id,
                    frame_hex.replace(" ", ""),
                    1 if rt.get("ok") else 0,
                    slip_err,
                    cobs_err,
                    "sandbox_probe",
                ),
            )
            if not verdict.accepted:
                # 谎报：游标停在合法刻度，登记拒帧廊，正式册零增。
                conn.execute(
                    """
                    INSERT INTO refuse_frames (source, frame_hex, reason_code, reason_text)
                    VALUES (?, ?, ?, ?)
                    """,
                    (
                        f"sandbox:{feed_id}" if feed_id is not None else "sandbox",
                        frame_hex.replace(" ", ""),
                        verdict.reason or LEN_LIE_REASON,
                        (
                            f"填充长度谎称: 声明{verdict.declared_len} "
                            f"剩余{verdict.remaining} 游标{verdict.cursor_before}停跳"
                        ),
                    ),
                )
        return {
            "decode_ok": bool(rt.get("ok")),
            "roundtrip": rt,
            "slip_error": slip_err,
            "cobs_error": cobs_err,
            "length_refused": not verdict.accepted,
            "refuse_reason": None if verdict.accepted else verdict.reason,
            "cursor": verdict.to_dict(),
        }

    def commit_formal(
        self,
        *,
        feed_id: int,
        frame_version_id: int,
        actor: str,
    ) -> dict[str, Any]:
        with db.transaction() as conn:
            feed = conn.execute(
                "SELECT * FROM telemetry_feeds WHERE id = ?", (feed_id,)
            ).fetchone()
            if not feed:
                return {"ok": False, "error": "unknown_feed"}
            ver = conn.execute(
                "SELECT * FROM frame_versions WHERE id = ? AND registered = 1",
                (frame_version_id,),
            ).fetchone()
            if not ver:
                return {"ok": False, "error": "version_unregistered"}
            rt = verify_roundtrip(feed["stuffed_hex"])
            if not rt.get("ok"):
                conn.execute(
                    """
                    INSERT INTO refuse_frames (source, frame_hex, reason_code, reason_text)
                    VALUES (?, ?, ?, ?)
                    """,
                    (
                        f"feed:{feed_id}",
                        feed["stuffed_hex"],
                        "decode_fail",
                        str(rt.get("error")),
                    ),
                )
                return {"ok": False, "error": "frame_decode_fail", "refused": True}
            # 刀10 甲路径：升册前在有界游标上裁决真实填充长度，
            # 谎报（会出框）一律拒跳，正式吊次册零增。
            verdict = SandboxCursor(conn).admit(len(bytes.fromhex(feed["stuffed_hex"])))
            if not verdict.accepted:
                conn.execute(
                    """
                    INSERT INTO refuse_frames (source, frame_hex, reason_code, reason_text)
                    VALUES (?, ?, ?, ?)
                    """,
                    (
                        f"feed:{feed_id}",
                        feed["stuffed_hex"],
                        verdict.reason or LEN_LIE_REASON,
                        (
                            f"升册长度谎称: 声明{verdict.declared_len} "
                            f"剩余{verdict.remaining} 游标{verdict.cursor_before}停跳"
                        ),
                    ),
                )
                return {
                    "ok": False,
                    "error": verdict.reason or LEN_LIE_REASON,
                    "refused": True,
                    "length_refused": True,
                    "cursor": verdict.to_dict(),
                }
            seq = BerthService(conn).next_sequence(feed["berth_id"])
            conn.execute(
                """
                INSERT INTO formal_hoist_entries
                (feed_id, berth_id, hoist_label, sequence_no, payload_hex, frame_version_id)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    feed_id,
                    feed["berth_id"],
                    feed["hoist_label"],
                    seq,
                    feed["raw_hex"],
                    frame_version_id,
                ),
            )
            BerthService(conn).audit(
                "formal_commit",
                f"feed={feed_id} seq={seq} ver={ver['label']}",
                actor,
            )
        return {"ok": True, "sequence_no": seq, "version": ver["label"]}

    def list_formal(self, berth_id: int | None = None) -> list[dict[str, Any]]:
        q = """
        SELECT f.id, f.sequence_no, f.hoist_label, f.payload_hex, f.committed_at,
               b.code AS berth_code, v.label AS version_label
        FROM formal_hoist_entries f
        JOIN berths b ON b.id = f.berth_id
        LEFT JOIN frame_versions v ON v.id = f.frame_version_id
        """
        args: tuple = ()
        if berth_id is not None:
            q += " WHERE f.berth_id = ?"
            args = (berth_id,)
        q += " ORDER BY f.id DESC LIMIT 200"
        with db.transaction() as conn:
            rows = conn.execute(q, args).fetchall()
        return [dict(r) for r in rows]

    def cursor_status(self, buffer_key: str = "default") -> dict[str, Any]:
        """沙箱游标当前刻度（填充帧沙箱页可见，证明游标不出框）。"""
        cursor = SandboxCursor().get(buffer_key)
        return {
            "buffer_key": buffer_key,
            "capacity": SANDBOX_CAPACITY,
            "cursor": cursor,
            "remaining": SANDBOX_CAPACITY - cursor,
            "in_bounds": 0 <= cursor <= SANDBOX_CAPACITY,
        }

    def reset_cursor(self, buffer_key: str = "default") -> dict[str, Any]:
        SandboxCursor().reset(buffer_key)
        return self.cursor_status(buffer_key)

    def list_feeds(self, limit: int = 50) -> list[dict[str, Any]]:
        with db.transaction() as conn:
            rows = conn.execute(
                """
                SELECT t.id, t.hoist_label, t.payload_preview, t.stuffed_hex, t.created_at,
                       b.code AS berth_code
                FROM telemetry_feeds t
                JOIN berths b ON b.id = t.berth_id
                ORDER BY t.id DESC LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return [dict(r) for r in rows]
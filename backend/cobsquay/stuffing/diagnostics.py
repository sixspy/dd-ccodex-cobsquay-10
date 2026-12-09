"""填充帧诊断辅助：用于 UI 提示与审计，不写入正式表。"""

from __future__ import annotations

from cobsquay.stuffing.cobs import cobs_decode
from cobsquay.stuffing.slip import END_BYTE, ESC_BYTE, count_end_markers, slip_decode, strip_trailing_garbage


def analyze_frame(frame: bytes) -> dict:
    ends = count_end_markers(frame)
    trimmed, garbage = strip_trailing_garbage(frame)
    inner, slip_err = slip_decode(frame, require_boundaries=True)
    cobs_err = None
    if slip_err is None and inner:
        _, cobs_err = cobs_decode(inner)
    return {
        "length": len(frame),
        "end_markers": ends,
        "trailing_garbage": garbage,
        "slip_error": slip_err,
        "cobs_error": cobs_err,
        "has_leading_end": bool(frame) and frame[0] == END_BYTE,
        "has_trailing_end": bool(frame) and frame[-1] == END_BYTE,
        "esc_ratio": round(sum(1 for b in frame if b == ESC_BYTE) / max(len(frame), 1), 4),
        "trimmed_len": len(trimmed),
    }


def human_summary(stats: dict) -> str:
    parts = []
    if not stats.get("has_leading_end") or not stats.get("has_trailing_end"):
        parts.append("END 未闭合")
    if stats.get("trailing_garbage"):
        parts.append(f"帧尾垃圾 {stats['trailing_garbage']} 字节")
    if stats.get("slip_error"):
        parts.append(f"SLIP:{stats['slip_error']}")
    if stats.get("cobs_error"):
        parts.append(f"COBS:{stats['cobs_error']}")
    if stats.get("end_markers", 0) > 2 and not stats.get("slip_error"):
        parts.append("疑似双 END 空帧")
    return "；".join(parts) if parts else "帧面检通过"
"""拒帧原因码目录（只读元数据）。"""

from __future__ import annotations

REASONS: dict[str, dict[str, str]] = {
    "decode_fail": {"label": "解码失败", "severity": "high"},
    "missing_leading_end": {"label": "缺起始END", "severity": "high"},
    "missing_trailing_end": {"label": "缺结束END", "severity": "high"},
    "esc_truncated": {"label": "ESC半截", "severity": "medium"},
    "esc_bad_follow": {"label": "ESC后继非法", "severity": "medium"},
    "cobs_code_oob": {"label": "COBS越界", "severity": "high"},
    "tail_garbage": {"label": "帧尾垃圾", "severity": "medium"},
    "empty_frame": {"label": "空帧", "severity": "low"},
    "bad_hex": {"label": "十六进制非法", "severity": "low"},
    "len_lie": {"label": "填充长度谎称", "severity": "high"},
    "len_negative": {"label": "填充长度为负", "severity": "high"},
    "len_not_int": {"label": "填充长度非整数", "severity": "medium"},
    "cursor_oob": {"label": "游标越界", "severity": "high"},
}


def list_reasons() -> list[dict[str, str]]:
    return [{"code": k, **v} for k, v in REASONS.items()]


def describe(code: str) -> dict[str, str]:
    meta = REASONS.get(code, {"label": code, "severity": "unknown"})
    return {"code": code, **meta}
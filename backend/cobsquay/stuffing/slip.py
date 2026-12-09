"""SLIP 风格帧界：END=0xC0，转义 ESC=0xDB。"""

from __future__ import annotations

END_BYTE = 0xC0
ESC_BYTE = 0xDB
ESC_END = 0xDC
ESC_ESC = 0xDD


def slip_encode(payload: bytes) -> bytes:
    """将载荷字节流转义并首尾加 END。"""
    if not isinstance(payload, (bytes, bytearray)):
        raise TypeError("payload 须为 bytes")
    out = bytearray([END_BYTE])
    for b in payload:
        if b == END_BYTE:
            out.extend((ESC_BYTE, ESC_END))
        elif b == ESC_BYTE:
            out.extend((ESC_BYTE, ESC_ESC))
        else:
            out.append(b)
    out.append(END_BYTE)
    return bytes(out)


def slip_decode(frame: bytes, *, require_boundaries: bool = True) -> tuple[bytes, str | None]:
    """
    解析 SLIP 帧。返回 (载荷, 错误码或 None)。
    错误码供主链路与拒帧廊展示，不抛异常。
    """
    if not frame:
        return b"", "empty"
    inner = frame
    if require_boundaries:
        if frame[0] != END_BYTE:
            return b"", "missing_leading_end"
        if len(frame) < 2 or frame[-1] != END_BYTE:
            return b"", "missing_trailing_end"
        inner = frame[1:-1]
    out = bytearray()
    i = 0
    while i < len(inner):
        b = inner[i]
        if b != ESC_BYTE:
            out.append(b)
            i += 1
            continue
        if i + 1 >= len(inner):
            return bytes(out), "esc_truncated"
        nxt = inner[i + 1]
        if nxt == ESC_END:
            out.append(END_BYTE)
        elif nxt == ESC_ESC:
            out.append(ESC_BYTE)
        else:
            return bytes(out), "esc_bad_follow"
        i += 2
    return bytes(out), None


def slip_frame_valid(frame: bytes) -> bool:
    """主链路快检：首尾 END 且转义完整。"""
    payload, err = slip_decode(frame, require_boundaries=True)
    if err:
        return False
    return payload is not None


def hex_preview(data: bytes, limit: int = 48) -> str:
    chunk = data[:limit]
    s = chunk.hex(" ")
    if len(data) > limit:
        s += " …"
    return s


def count_end_markers(frame: bytes) -> int:
    return sum(1 for b in frame if b == END_BYTE)


def strip_trailing_garbage(frame: bytes) -> tuple[bytes, int]:
    """检测首个闭合 END 后的尾随字节数（用于诊断刀7）。"""
    if not frame or frame[0] != END_BYTE:
        return frame, 0
    depth = 0
    for idx, b in enumerate(frame):
        if b == END_BYTE:
            if idx == 0:
                continue
            rest = len(frame) - idx - 1
            if rest > 0:
                return frame[: idx + 1], rest
            return frame, 0
    return frame, 0
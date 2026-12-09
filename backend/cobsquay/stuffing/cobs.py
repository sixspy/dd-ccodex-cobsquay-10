"""COBS 码点编码（零字节替换），可与 SLIP 帧拼接用于吊次遥测投喂。"""

from __future__ import annotations

COBS_MAX_RUN = 254


def cobs_encode(data: bytes) -> bytes:
    """标准 COBS：输出中不含 0x00，末尾追加 0x00 作为记录界。"""
    if not data:
        return bytes([1, 0])
    out = bytearray()
    code_idx = 0
    out.append(0)
    distance = 1
    for b in data:
        if b == 0:
            out[code_idx] = distance
            code_idx = len(out)
            out.append(0)
            distance = 1
        else:
            if distance == COBS_MAX_RUN:
                out[code_idx] = distance
                code_idx = len(out)
                out.append(0)
                distance = 1
            out.append(b)
            distance += 1
    out[code_idx] = distance
    out.append(0)
    return bytes(out)


def cobs_decode(blob: bytes) -> tuple[bytes, str | None]:
    if not blob:
        return b"", "empty_cobs"
    if blob[-1] != 0:
        return b"", "cobs_missing_zero"
    data = blob[:-1]
    out = bytearray()
    idx = 0
    while idx < len(data):
        code = data[idx]
        if code < 1 or code > COBS_MAX_RUN:
            return bytes(out), "cobs_code_oob"
        idx += 1
        if idx + code - 1 > len(data) + (0 if code == 1 else 0):
            return bytes(out), "cobs_code_oob"
        for _ in range(code - 1):
            if idx >= len(data):
                return bytes(out), "cobs_truncated"
            out.append(data[idx])
            idx += 1
        if code < COBS_MAX_RUN and idx < len(data):
            out.append(0)
    return bytes(out), None


def wrap_telemetry_cobs_slip(telemetry: bytes) -> bytes:
    """主链路：先 COBS 再 SLIP 成帧。"""
    from cobsquay.stuffing.slip import slip_encode

    cobsed = cobs_encode(telemetry)
    return slip_encode(cobsed)


def unwrap_telemetry_cobs_slip(frame: bytes) -> tuple[bytes, str | None]:
    from cobsquay.stuffing.slip import slip_decode

    inner, slip_err = slip_decode(frame, require_boundaries=True)
    if slip_err:
        return b"", f"slip:{slip_err}"
    plain, cobs_err = cobs_decode(inner)
    if cobs_err:
        return b"", f"cobs:{cobs_err}"
    return plain, None
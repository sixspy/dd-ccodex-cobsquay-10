"""
COBS/SLIP 组合协议备注（港口吊具遥测母仓）

END  = 0xC0  帧界
ESC  = 0xDB  转义 introducer
ESC_END = 0xDC  转义后的 END 字节
ESC_ESC = 0xDD  转义后的 ESC 字节

主链路字节序：
  明文 telemetry bytes
    -> cobs_encode (插入距离码，尾部 0x00)
    -> slip_encode (转义 END/ESC，外包 END)

解码失败不得写入 formal_hoist_entries；应登记 refuse_frames。
"""

from __future__ import annotations

from cobsquay.stuffing.slip import END_BYTE, ESC_BYTE, ESC_END, ESC_ESC

CONSTANTS = {
    "END": END_BYTE,
    "ESC": ESC_BYTE,
    "ESC_END": ESC_END,
    "ESC_ESC": ESC_ESC,
}


def constants_doc() -> list[dict[str, int | str]]:
    return [{"name": k, "value": v, "hex": f"0x{v:02X}"} for k, v in CONSTANTS.items()]
"""吊次遥测投喂主链路：载荷 → COBS → SLIP。"""

from __future__ import annotations

from typing import Any

from cobsquay.stuffing.cobs import unwrap_telemetry_cobs_slip, wrap_telemetry_cobs_slip
from cobsquay.stuffing.slip import hex_preview


def parse_payload_input(raw: str | bytes) -> tuple[bytes, str | None]:
    if isinstance(raw, bytes):
        return raw, None
    text = raw.strip()
    if not text:
        return b"", "empty_payload"
    if text.startswith("hex:"):
        try:
            return bytes.fromhex(text[4:].replace(" ", "")), None
        except ValueError:
            return b"", "bad_hex"
    return text.encode("utf-8"), None


def build_stuffed_frame(payload: bytes) -> dict[str, Any]:
    frame = wrap_telemetry_cobs_slip(payload)
    return {
        "payload_len": len(payload),
        "payload_preview": hex_preview(payload, 32),
        "stuffed_hex": frame.hex(),
        "stuffed_len": len(frame),
    }


class HoistPipeline:
    """吊次投喂管线门面，供服务层与测试引用。"""

    @staticmethod
    def parse(raw: str | bytes) -> tuple[bytes, str | None]:
        return parse_payload_input(raw)

    @staticmethod
    def stuff(payload: bytes) -> dict[str, Any]:
        return build_stuffed_frame(payload)

    @staticmethod
    def verify(frame_hex: str) -> dict[str, Any]:
        return verify_roundtrip(frame_hex)

    def run(self, raw: str) -> dict[str, Any]:
        payload, err = self.parse(raw)
        if err:
            return {"ok": False, "error": err}
        built = self.stuff(payload)
        check = self.verify(built["stuffed_hex"])
        return {"ok": True, **built, "roundtrip": check}


def verify_roundtrip(frame_hex: str) -> dict[str, Any]:
    try:
        frame = bytes.fromhex(frame_hex.replace(" ", ""))
    except ValueError:
        return {"ok": False, "error": "bad_hex"}
    plain, err = unwrap_telemetry_cobs_slip(frame)
    return {
        "ok": err is None,
        "error": err,
        "payload_hex": plain.hex() if plain else "",
        "payload_len": len(plain),
    }
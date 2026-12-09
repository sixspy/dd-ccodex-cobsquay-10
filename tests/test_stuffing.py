from cobsquay.stuffing.cobs import cobs_decode, cobs_encode, unwrap_telemetry_cobs_slip, wrap_telemetry_cobs_slip
from cobsquay.stuffing.slip import END_BYTE, slip_decode, slip_encode


def test_slip_roundtrip():
    payload = b"quay hoist telemetry \xc0\xaf"
    frame = slip_encode(payload)
    assert frame[0] == END_BYTE and frame[-1] == END_BYTE
    out, err = slip_decode(frame)
    assert err is None
    assert out == payload


def test_cobs_roundtrip():
    data = b"HOIST\x00ALPHA\x00"
    coded = cobs_encode(data)
    plain, err = cobs_decode(coded)
    assert err is None
    assert plain == data


def test_mainline_wrap():
    telem = b"QCARGO-112"
    frame = wrap_telemetry_cobs_slip(telem)
    back, err = unwrap_telemetry_cobs_slip(frame)
    assert err is None
    assert back == telem
from camera_control.protocol import OledPoint, ProtocolEncoder, compute_crc


def test_crc_round_trip() -> None:
    body = "PING|15|-"
    crc = compute_crc(body)
    assert len(crc) == 2


def test_draw_frame_shape() -> None:
    encoder = ProtocolEncoder()
    frame = encoder.draw([OledPoint(10, 3), OledPoint(11, 4), OledPoint(12, 5)])

    body, crc_with_newline = frame.rsplit("|", maxsplit=1)
    crc = crc_with_newline.strip()

    assert frame.startswith("DRAW|0|10,3;11,4;12,5|")
    assert compute_crc(body) == crc

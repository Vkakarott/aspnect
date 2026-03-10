from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum


class FrameType(StrEnum):
    PING = "PING"
    CLEAR = "CLEAR"
    DRAW = "DRAW"


@dataclass(frozen=True)
class OledPoint:
    x: int
    y: int


def compute_crc(body: str) -> str:
    checksum = 0
    for byte in body.encode("ascii", errors="strict"):
        checksum ^= byte
    return f"{checksum:02X}"


class ProtocolEncoder:
    def __init__(self) -> None:
        self._seq = 0

    def _next_seq(self) -> int:
        seq = self._seq
        self._seq = (self._seq + 1) % 65536
        return seq

    def _compose(self, frame_type: FrameType, payload: str) -> str:
        body = f"{frame_type.value}|{self._next_seq()}|{payload}"
        crc = compute_crc(body)
        return f"{body}|{crc}\n"

    def ping(self) -> str:
        return self._compose(FrameType.PING, "-")

    def clear(self) -> str:
        return self._compose(FrameType.CLEAR, "-")

    def draw(self, points: list[OledPoint]) -> str:
        if not points:
            raise ValueError("DRAW frame requires at least one point")
        if len(points) > 32:
            raise ValueError("DRAW frame supports up to 32 points")

        payload = ";".join(f"{p.x},{p.y}" for p in points)
        return self._compose(FrameType.DRAW, payload)

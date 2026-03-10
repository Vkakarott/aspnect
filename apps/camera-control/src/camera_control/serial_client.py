from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from loguru import logger

from camera_control.protocol import OledPoint, ProtocolEncoder

try:
    import serial
except Exception:
    serial = None


@dataclass
class SerialSettings:
    port: str
    baudrate: int = 115200
    timeout: float = 0.01
    write_timeout: float | None = None


class EspSerialClient:
    def __init__(self, settings: SerialSettings) -> None:
        self._settings = settings
        self._encoder = ProtocolEncoder()
        self._serial: Any | None = None

    @property
    def is_connected(self) -> bool:
        return self._serial is not None

    def connect(self) -> None:
        if serial is None:
            raise RuntimeError("pyserial is unavailable. Install dependencies first.")

        self._serial = serial.Serial(
            self._settings.port,
            self._settings.baudrate,
            timeout=self._settings.timeout,
            write_timeout=self._settings.write_timeout,
        )
        logger.info("Serial connected on {} @ {}", self._settings.port, self._settings.baudrate)

    def close(self) -> None:
        if self._serial is not None:
            self._serial.close()
            logger.info("Serial disconnected")
        self._serial = None

    def _send(self, frame: str) -> None:
        if self._serial is None:
            return
        try:
            self._serial.write(frame.encode("ascii", errors="strict"))
        except serial.SerialTimeoutException:
            logger.warning("Serial write timeout: dropping frame")
        except serial.SerialException as exc:
            logger.warning("Serial write failed: {}", exc)

    def send_ping(self) -> None:
        self._send(self._encoder.ping())

    def send_clear(self) -> None:
        logger.debug("tx: CLEAR")
        self._send(self._encoder.clear())

    def send_draw_points(self, points: list[OledPoint]) -> None:
        if not points:
            return
        logger.debug("tx: DRAW count={} first={}", len(points), points[0])
        self._send(self._encoder.draw(points[:32]))

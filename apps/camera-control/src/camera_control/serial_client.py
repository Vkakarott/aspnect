from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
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
    write_timeout: float = 0.01


class EspSerialClient:
    def __init__(self, settings: SerialSettings) -> None:
        self._settings = settings
        self._encoder = ProtocolEncoder()
        self._serial: Any | None = None
        self._port_candidates = self._build_port_candidates(settings.port)
        self._active_port_index = 0
        self._consecutive_write_timeouts = 0

    @property
    def is_connected(self) -> bool:
        return self._serial is not None

    def connect(self) -> None:
        if serial is None:
            raise RuntimeError("pyserial is unavailable. Install dependencies first.")
        self._open_active_port()

    def close(self) -> None:
        if self._serial is not None:
            self._serial.close()
            logger.info("Serial disconnected")
        self._serial = None
        self._consecutive_write_timeouts = 0

    def _build_port_candidates(self, port: str) -> list[str]:
        candidates = [port]

        path = Path(port)
        name = path.name
        if name.startswith("cu."):
            twin = str(path.with_name("tty." + name[3:]))
            if twin not in candidates:
                candidates.append(twin)
        elif name.startswith("tty."):
            twin = str(path.with_name("cu." + name[4:]))
            if twin not in candidates:
                candidates.append(twin)

        return candidates

    def _open_active_port(self) -> None:
        target_port = self._port_candidates[self._active_port_index]
        self._serial = serial.Serial(
            target_port,
            self._settings.baudrate,
            timeout=self._settings.timeout,
            write_timeout=self._settings.write_timeout,
        )
        self._consecutive_write_timeouts = 0
        logger.info("Serial connected on {} @ {}", target_port, self._settings.baudrate)

    def _rotate_port(self) -> None:
        if len(self._port_candidates) <= 1:
            return

        next_index = (self._active_port_index + 1) % len(self._port_candidates)
        if next_index == self._active_port_index:
            return

        current = self._port_candidates[self._active_port_index]
        target = self._port_candidates[next_index]
        logger.warning("Serial reconnect: switching port from {} to {}", current, target)

        try:
            if self._serial is not None:
                self._serial.close()
        finally:
            self._serial = None

        self._active_port_index = next_index
        try:
            self._open_active_port()
        except Exception as exc:
            logger.warning("Serial reconnect failed on {}: {}", target, exc)

    def _send(self, frame: str) -> None:
        if self._serial is None:
            return
        try:
            self._serial.write(frame.encode("ascii", errors="strict"))
            self._consecutive_write_timeouts = 0
        except serial.SerialTimeoutException:
            logger.warning("Serial write timeout: dropping frame")
            self._consecutive_write_timeouts += 1
            if self._consecutive_write_timeouts >= 5:
                self._rotate_port()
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

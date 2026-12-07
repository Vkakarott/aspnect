from __future__ import annotations

import argparse
import time
from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np
from loguru import logger

from camera_control.config import (
    DEFAULT_CONFIG_PATH,
    SHIPPED_DEVICES_DIR,
    OledConfig,
    RuntimeConfig,
    available_devices,
    load_config,
)
from camera_control.protocol import OledPoint
from camera_control.serial_client import EspSerialClient, SerialSettings
from camera_control.tracking import HandState, HandTracker


@dataclass(frozen=True)
class Roi:
    left: int
    top: int
    width: int
    height: int

    @property
    def right(self) -> int:
        return self.left + self.width - 1

    @property
    def bottom(self) -> int:
        return self.top + self.height - 1

    def contains(self, x: int, y: int) -> bool:
        return self.left <= x <= self.right and self.top <= y <= self.bottom


def compute_oled_roi(frame_width: int, frame_height: int, cfg: RuntimeConfig) -> Roi:
    aspect = cfg.oled.width / cfg.oled.height
    max_w = int(frame_width * cfg.overlay.roi_fill_ratio)
    max_h = int(frame_height * cfg.overlay.roi_fill_ratio)

    width = max_w
    height = int(width / aspect)
    if height > max_h:
        height = max_h
        width = int(height * aspect)

    left = (frame_width - width) // 2
    top = (frame_height - height) // 2
    return Roi(left=left, top=top, width=width, height=height)


def normalized_to_pixel(hand: HandState, frame_width: int, frame_height: int) -> tuple[int, int]:
    x = int(hand.index_tip.x * frame_width)
    y = int(hand.index_tip.y * frame_height)
    return x, y


def pixel_to_oled(x: int, y: int, roi: Roi, cfg: RuntimeConfig) -> OledPoint:
    rx = (x - roi.left) / max(roi.width - 1, 1)
    ry = (y - roi.top) / max(roi.height - 1, 1)

    ox = int(np.clip(rx * (cfg.oled.width - 1), 0, cfg.oled.width - 1))
    oy = int(np.clip(ry * (cfg.oled.height - 1), 0, cfg.oled.height - 1))
    return OledPoint(x=ox, y=oy)


def oled_step(a: OledPoint, b: OledPoint) -> int:
    return max(abs(a.x - b.x), abs(a.y - b.y))


def overlay_label(oled: OledConfig) -> str:
    """Caption for the ROI box: the device canvas, not the ROI size in camera pixels."""
    return f"Canvas OLED {oled.width}x{oled.height}"


def draw_overlay(frame: np.ndarray, canvas: np.ndarray, roi: Roi, oled: OledConfig, status: str) -> None:
    overlay = frame.copy()
    cv2.rectangle(overlay, (roi.left, roi.top), (roi.right, roi.bottom), (80, 220, 80), 2)
    cv2.addWeighted(overlay, 0.92, frame, 0.08, 0, frame)

    frame_roi = frame[roi.top : roi.bottom + 1, roi.left : roi.right + 1]
    frame_roi[:, :, 1] = np.maximum(frame_roi[:, :, 1], canvas)

    cv2.putText(
        frame,
        overlay_label(oled),
        (roi.left, roi.top - 12),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.55,
        (80, 220, 80),
        2,
    )
    cv2.putText(frame, status, (18, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
    cv2.putText(frame, "Dedo indicador = desenhar | Pinça = apagar | Q = sair", (18, frame.shape[0] - 18), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (220, 220, 220), 1)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="ESPNECT camera controller")
    parser.add_argument(
        "--config",
        type=Path,
        default=DEFAULT_CONFIG_PATH,
        help="Config base (YAML). Padrão: configs/default.yaml do app. Caminho relativo é lido a partir do diretório atual.",
    )
    parser.add_argument(
        "--device",
        required=True,
        choices=available_devices(SHIPPED_DEVICES_DIR),
        help="Dispositivo alvo (perfil em configs/devices/<nome>.yaml); define o tamanho do canvas.",
    )
    parser.add_argument("--serial-port", type=str, default=None, help="Porta serial do dispositivo. Ex: /dev/tty.usbmodemXXXX")
    parser.add_argument("--baudrate", type=int, default=115200)
    return parser.parse_args(argv)


def load_runtime_config(args: argparse.Namespace) -> RuntimeConfig:
    """Base config from --config (as given by the user) plus the shipped device profile."""
    base_path = args.config if args.config.exists() else None
    return load_config(base_path, SHIPPED_DEVICES_DIR / f"{args.device}.yaml")


def run() -> int:
    args = parse_args()
    cfg = load_runtime_config(args)
    logger.info("Dispositivo {}: canvas {}x{}", args.device, cfg.oled.width, cfg.oled.height)

    cap = cv2.VideoCapture(cfg.camera.camera_index)
    if not cap.isOpened():
        logger.error("Falha ao abrir camera index={}", cfg.camera.camera_index)
        return 1

    cap.set(cv2.CAP_PROP_FRAME_WIDTH, cfg.camera.frame_width)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, cfg.camera.frame_height)

    serial_client: EspSerialClient | None = None
    if args.serial_port:
        serial_client = EspSerialClient(SerialSettings(port=args.serial_port, baudrate=args.baudrate))
        try:
            serial_client.connect()
            serial_client.send_ping()
        except Exception as exc:
            logger.warning("Nao foi possivel abrir serial {}: {}", args.serial_port, exc)
            serial_client = None

    tracker = HandTracker(
        min_detection_confidence=cfg.tracking.min_detection_confidence,
        min_tracking_confidence=cfg.tracking.min_tracking_confidence,
        max_num_hands=cfg.tracking.max_num_hands,
        hand_landmarker_task_path=cfg.tracking.hand_landmarker_task_path,
    )

    ret, frame = cap.read()
    if not ret:
        logger.error("Falha ao capturar frame inicial")
        cap.release()
        tracker.close()
        return 1

    if cfg.camera.mirror_preview:
        frame = cv2.flip(frame, 1)

    roi = compute_oled_roi(frame.shape[1], frame.shape[0], cfg)
    canvas = np.zeros((roi.height, roi.width), dtype=np.uint8)

    last_draw_px: tuple[int, int] | None = None
    last_draw_oled: OledPoint | None = None
    last_serial_send_ts = 0.0
    pinch_frames = 0
    clear_cooldown = 0

    logger.info("Camera loop iniciado. Pressione Q para sair.")

    while True:
        ok, frame = cap.read()
        if not ok:
            logger.warning("Frame perdido; encerrando")
            break

        if cfg.camera.mirror_preview:
            frame = cv2.flip(frame, 1)

        hand, hand_landmarks = tracker.detect(frame)
        tracker.draw_landmarks(frame, hand_landmarks)

        status = "Sem mao"
        should_draw = False

        if clear_cooldown > 0:
            clear_cooldown -= 1

        if hand is not None:
            fingertip_x, fingertip_y = normalized_to_pixel(hand, frame.shape[1], frame.shape[0])
            in_roi = roi.contains(fingertip_x, fingertip_y)
            index_only = hand.is_index_only()
            pinch = hand.thumb_index_distance() < cfg.gesture.pinch_clear_distance_norm

            if pinch:
                pinch_frames += 1
            else:
                pinch_frames = 0

            if pinch_frames >= cfg.gesture.pinch_hold_frames and clear_cooldown == 0:
                canvas.fill(0)
                last_draw_px = None
                last_draw_oled = None
                last_serial_send_ts = 0.0
                clear_cooldown = cfg.gesture.clear_cooldown_frames
                if serial_client is not None:
                    serial_client.send_clear()
                status = "LIMPO (pinça)"
                pinch_frames = 0
            else:
                should_draw = index_only and in_roi
                if should_draw:
                    status = "Desenhando"
                elif index_only and not in_roi:
                    status = "Indicador fora da caixa"
                elif pinch:
                    status = "Segure pinça para apagar"
                else:
                    status = "Mostre so o indicador"

                if should_draw:
                    rel_x = fingertip_x - roi.left
                    rel_y = fingertip_y - roi.top
                    if last_draw_px is None:
                        cv2.circle(canvas, (rel_x, rel_y), 1, 255, -1)
                    else:
                        cv2.line(
                            canvas,
                            (last_draw_px[0] - roi.left, last_draw_px[1] - roi.top),
                            (rel_x, rel_y),
                            255,
                            2,
                        )

                    current_oled = pixel_to_oled(fingertip_x, fingertip_y, roi, cfg)
                    if serial_client is not None:
                        now = time.monotonic()
                        min_interval = 1.0 / max(cfg.gesture.max_draw_fps, 1.0)
                        can_send_now = (now - last_serial_send_ts) >= min_interval

                        if last_draw_oled is None:
                            if can_send_now:
                                serial_client.send_draw_points([current_oled])
                                last_serial_send_ts = now
                        else:
                            step = oled_step(last_draw_oled, current_oled)
                            if step >= cfg.gesture.min_oled_step_px and can_send_now:
                                # ESP renderer already stitches consecutive points.
                                serial_client.send_draw_points([current_oled])
                                last_serial_send_ts = now
                    last_draw_oled = current_oled
                    last_draw_px = (fingertip_x, fingertip_y)
                else:
                    last_draw_px = None
                    last_draw_oled = None
                    last_serial_send_ts = 0.0
        else:
            last_draw_px = None
            last_draw_oled = None
            last_serial_send_ts = 0.0
            pinch_frames = 0

        draw_overlay(frame, canvas, roi, cfg.oled, status)
        cv2.imshow(cfg.overlay.window_name, frame)

        key = cv2.waitKey(1) & 0xFF
        if key in (ord("q"), 27):
            break
        if key == ord("c"):
            canvas.fill(0)
            last_draw_px = None
            last_draw_oled = None
            last_serial_send_ts = 0.0
            if serial_client is not None:
                serial_client.send_clear()

    cap.release()
    cv2.destroyAllWindows()
    tracker.close()
    if serial_client is not None:
        serial_client.close()

    return 0

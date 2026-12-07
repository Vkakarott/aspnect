from __future__ import annotations

from dataclasses import dataclass, fields
from pathlib import Path
from typing import Any

import yaml


@dataclass(frozen=True)
class OledConfig:
    width: int = 128
    height: int = 64


@dataclass(frozen=True)
class CameraConfig:
    camera_index: int = 0
    frame_width: int = 1280
    frame_height: int = 720
    mirror_preview: bool = True


@dataclass(frozen=True)
class TrackingConfig:
    min_detection_confidence: float = 0.6
    min_tracking_confidence: float = 0.6
    max_num_hands: int = 1
    hand_landmarker_task_path: str = "assets/models/hand_landmarker.task"


@dataclass(frozen=True)
class GestureConfig:
    pinch_clear_distance_norm: float = 0.05
    pinch_hold_frames: int = 8
    clear_cooldown_frames: int = 24
    min_oled_step_px: int = 3
    max_draw_fps: float = 10.0


@dataclass(frozen=True)
class OverlayConfig:
    roi_fill_ratio: float = 0.78
    window_name: str = "ESPNECT Camera Input"


@dataclass(frozen=True)
class RuntimeConfig:
    oled: OledConfig = OledConfig()
    camera: CameraConfig = CameraConfig()
    tracking: TrackingConfig = TrackingConfig()
    gesture: GestureConfig = GestureConfig()
    overlay: OverlayConfig = OverlayConfig()



def _build_dataclass(dc_type: type, data: dict[str, Any]) -> Any:
    valid_keys = {item.name for item in fields(dc_type)}
    filtered = {k: v for k, v in data.items() if k in valid_keys}
    return dc_type(**filtered)


def load_config(path: str | Path | None) -> RuntimeConfig:
    if path is None:
        return RuntimeConfig()

    raw = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        return RuntimeConfig()

    return RuntimeConfig(
        oled=_build_dataclass(OledConfig, raw.get("oled", {})),
        camera=_build_dataclass(CameraConfig, raw.get("camera", {})),
        tracking=_build_dataclass(TrackingConfig, raw.get("tracking", {})),
        gesture=_build_dataclass(GestureConfig, raw.get("gesture", {})),
        overlay=_build_dataclass(OverlayConfig, raw.get("overlay", {})),
    )

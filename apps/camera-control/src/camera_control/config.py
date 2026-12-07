from __future__ import annotations

from dataclasses import dataclass, fields, replace
from pathlib import Path
from typing import Any

import yaml

# Anchored to the package location so the CLI works from any working directory.
APP_DIR = Path(__file__).resolve().parents[2]
SHIPPED_DEVICES_DIR = APP_DIR / "configs" / "devices"
DEFAULT_CONFIG_PATH = APP_DIR / "configs" / "default.yaml"


@dataclass(frozen=True)
class OledConfig:
    """Logical canvas of the target device; real values come from configs/devices/<name>.yaml."""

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


def _read_yaml(path: str | Path) -> dict[str, Any]:
    raw = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    return raw if isinstance(raw, dict) else {}


def available_devices(devices_dir: str | Path) -> list[str]:
    """Names of the device profiles (one <name>.yaml per supported device)."""
    return sorted(item.stem for item in Path(devices_dir).glob("*.yaml"))


def load_device_oled(path: str | Path) -> OledConfig:
    """Canvas size declared by a device profile; it must match the firmware."""
    oled = _read_yaml(path).get("oled")
    if not isinstance(oled, dict) or not {"width", "height"} <= oled.keys():
        raise ValueError(f"Perfil de dispositivo sem oled.width/oled.height: {path}")
    return OledConfig(width=int(oled["width"]), height=int(oled["height"]))


def load_config(
    path: str | Path | None, device_path: str | Path | None = None
) -> RuntimeConfig:
    cfg = _with_app_relative_model(_load_base_config(path))
    if device_path is None:
        return cfg
    return replace(cfg, oled=load_device_oled(device_path))


def _with_app_relative_model(cfg: RuntimeConfig) -> RuntimeConfig:
    """Relative model paths in a config are relative to the app dir, not the working dir."""
    model = Path(cfg.tracking.hand_landmarker_task_path)
    if model.is_absolute():
        return cfg
    tracking = replace(cfg.tracking, hand_landmarker_task_path=str(APP_DIR / model))
    return replace(cfg, tracking=tracking)


def _load_base_config(path: str | Path | None) -> RuntimeConfig:
    if path is None:
        return RuntimeConfig()

    raw = _read_yaml(path)
    if not raw:
        return RuntimeConfig()

    return RuntimeConfig(
        oled=_build_dataclass(OledConfig, raw.get("oled", {})),
        camera=_build_dataclass(CameraConfig, raw.get("camera", {})),
        tracking=_build_dataclass(TrackingConfig, raw.get("tracking", {})),
        gesture=_build_dataclass(GestureConfig, raw.get("gesture", {})),
        overlay=_build_dataclass(OverlayConfig, raw.get("overlay", {})),
    )

from pathlib import Path

import pytest

from camera_control.config import available_devices, load_config, load_device_oled

APP_DIR = Path(__file__).resolve().parents[1]
SHIPPED_DEVICES_DIR = APP_DIR / "configs" / "devices"


def _write(path: Path, text: str) -> Path:
    path.write_text(text, encoding="utf-8")
    return path


def test_available_devices_lists_profile_names(tmp_path: Path) -> None:
    _write(tmp_path / "board-b.yaml", "oled: {width: 1, height: 1}\n")
    _write(tmp_path / "board-a.yaml", "oled: {width: 1, height: 1}\n")
    _write(tmp_path / "notes.txt", "ignored\n")

    assert available_devices(tmp_path) == ["board-a", "board-b"]


def test_load_config_takes_canvas_from_device_profile(tmp_path: Path) -> None:
    base = _write(tmp_path / "default.yaml", "camera:\n  camera_index: 2\n")
    device = _write(tmp_path / "dev.yaml", "oled:\n  width: 72\n  height: 32\n")

    cfg = load_config(base, device)

    assert (cfg.oled.width, cfg.oled.height) == (72, 32)
    assert cfg.camera.camera_index == 2


def test_device_profile_without_canvas_is_rejected(tmp_path: Path) -> None:
    device = _write(tmp_path / "dev.yaml", "name: sem canvas\n")

    with pytest.raises(ValueError):
        load_device_oled(device)


@pytest.mark.parametrize(
    ("device", "expected"),
    [("esp32c3-042", (72, 32)), ("heltec-v2", (128, 64))],
)
def test_shipped_profiles_match_firmware_canvas(
    device: str, expected: tuple[int, int]
) -> None:
    oled = load_device_oled(SHIPPED_DEVICES_DIR / f"{device}.yaml")

    assert (oled.width, oled.height) == expected


def test_relative_model_path_resolves_from_app_dir(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)

    cfg = load_config(APP_DIR / "configs" / "default.yaml")

    model = Path(cfg.tracking.hand_landmarker_task_path)
    assert model == APP_DIR / "assets" / "models" / "hand_landmarker.task"
    assert model.exists()


def test_absolute_model_path_is_kept(tmp_path: Path) -> None:
    model = tmp_path / "custom.task"
    base = _write(
        tmp_path / "base.yaml",
        f"tracking:\n  hand_landmarker_task_path: {model}\n",
    )

    cfg = load_config(base)

    assert Path(cfg.tracking.hand_landmarker_task_path) == model

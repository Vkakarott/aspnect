from pathlib import Path

import pytest

from camera_control.app import load_runtime_config, parse_args

APP_DIR = Path(__file__).resolve().parents[1]
DEFAULT_CONFIG = APP_DIR / "configs" / "default.yaml"


@pytest.mark.parametrize(
    ("device", "expected"),
    [("esp32c3-042", (72, 32)), ("heltec-v2", (128, 64))],
)
def test_device_resolves_outside_app_dir_with_explicit_config(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    device: str,
    expected: tuple[int, int],
) -> None:
    monkeypatch.chdir(tmp_path)

    args = parse_args(["--device", device, "--config", str(DEFAULT_CONFIG)])
    cfg = load_runtime_config(args)

    assert (cfg.oled.width, cfg.oled.height) == expected


def test_device_resolves_outside_app_dir_without_config(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)

    cfg = load_runtime_config(parse_args(["--device", "heltec-v2"]))

    assert (cfg.oled.width, cfg.oled.height) == (128, 64)


def test_unknown_device_is_rejected() -> None:
    with pytest.raises(SystemExit):
        parse_args(["--device", "nao-existe"])


def test_default_config_is_the_app_config_from_any_dir(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)

    args = parse_args(["--device", "esp32c3-042"])
    cfg = load_runtime_config(args)

    assert args.config == DEFAULT_CONFIG
    assert Path(cfg.tracking.hand_landmarker_task_path).exists()

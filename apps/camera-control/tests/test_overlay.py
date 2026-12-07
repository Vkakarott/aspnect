from camera_control.app import overlay_label
from camera_control.config import OledConfig


def test_overlay_label_shows_device_canvas_not_roi_pixels() -> None:
    assert overlay_label(OledConfig(width=72, height=32)) == "Canvas OLED 72x32"

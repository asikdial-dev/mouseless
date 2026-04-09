import json
from pathlib import Path
from . import config
from .modes import ControlMode, VALID_MODE_VALUES

SETTINGS_FILE = Path(__file__).resolve().parent.parent / "settings.json"

DEFAULT_SETTINGS: dict = {
    "cursor_speed_multiplier": config.CURSOR_SPEED_MULTIPLIER,
    "cursor_smoothing_alpha":  config.CURSOR_SMOOTHING_ALPHA,
    "scroll_step":             config.SCROLL_STEP,
    "control_mode":            config.CONTROL_MODE,
    "camera_index":            config.CAMERA_INDEX,
}


def load_settings() -> dict:
    if not SETTINGS_FILE.exists():
        return DEFAULT_SETTINGS.copy()
    try:
        data = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            return DEFAULT_SETTINGS.copy()
        out = DEFAULT_SETTINGS.copy()
        for k in DEFAULT_SETTINGS:
            if k in data:
                out[k] = data[k]
        return out
    except Exception:
        return DEFAULT_SETTINGS.copy()


def save_settings(settings: dict):
    try:
        SETTINGS_FILE.write_text(json.dumps(settings, indent=2), encoding="utf-8")
    except Exception as e:
        print("Settings save error:", e)


def apply_settings_to_config(settings: dict):
    config.CURSOR_SPEED_MULTIPLIER = float(
        settings.get("cursor_speed_multiplier", config.CURSOR_SPEED_MULTIPLIER))

    config.CURSOR_SMOOTHING_ALPHA = float(
        settings.get("cursor_smoothing_alpha", config.CURSOR_SMOOTHING_ALPHA))

    config.SCROLL_STEP = int(
        settings.get("scroll_step", config.SCROLL_STEP))

    mode = settings.get("control_mode", config.CONTROL_MODE)
    config.CONTROL_MODE = mode if mode in VALID_MODE_VALUES else ControlMode.TWO_HAND.value

    try:
        cam = int(settings.get("camera_index", config.CAMERA_INDEX))
        config.CAMERA_INDEX = cam if 0 <= cam <= 10 else 0
    except Exception:
        config.CAMERA_INDEX = 0
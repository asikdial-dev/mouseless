from .modes import ControlMode

# ── Camera ──────────────────────────────────────────────
CAMERA_INDEX = 0
WINDOW_TITLE = "Mouseless – Hand Motion Virtual Mouse"

# ── Cursor ──────────────────────────────────────────────
CURSOR_SMOOTHING_ALPHA   = 0.6   # 0.0 = frozen, 1.0 = instant (no smooth)
CURSOR_SPEED_MULTIPLIER  = 1.0   # UI slider overrides this at runtime

# Legacy ratio-based params (kept for compatibility)
CURSOR_DEADZONE_SQ   = 25
CURSOR_SLOW_RANGE_SQ = 900
CURSOR_SMOOTH_FACTOR = 0.07
CURSOR_FAST_FACTOR   = 2.1

# ── Scroll ──────────────────────────────────────────────
SCROLL_STEP = 120

# ── Gesture sensitivity ─────────────────────────────────
PINCH_THRESHOLD = 0.3

# ── Control mode ────────────────────────────────────────
CONTROL_MODE = ControlMode.TWO_HAND.value
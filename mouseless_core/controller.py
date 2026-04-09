import pyautogui
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
import screen_brightness_control as sbcontrol

from .gestures import Gest
from . import config
from .action_feedback import log_action

pyautogui.FAILSAFE = False


class Controller:
    """
    All gesture → OS action mappings live here.
    Uses class-level state so it works without instantiation.
    All tunable values are read from config at call time (runtime-changeable).
    """

    # ── state ────────────────────────────────────────────
    flag             = False
    grabflag         = False
    pinchmajorflag   = False
    pinchminorflag   = False
    pinchstartxcoord = None
    pinchstartycoord = None
    pinchdirectionflag = None
    prevpinchlv      = 0
    pinchlv          = 0
    framecount       = 0
    prev_hand        = None          # (smoothed_x, smoothed_y) in screen px

    # ── cursor position (smooth absolute mapping) ────────

    @staticmethod
    def get_position(hand_result):
        """
        Absolute-mapping + exponential smoothing.
        No delta*ratio tricks → no sudden jumps.
        """
        lm  = hand_result.landmark
        sx, sy = pyautogui.size()

        # Landmark 8 = index fingertip
        x_raw = lm[8].x * sx
        y_raw = lm[8].y * sy

        alpha = config.CURSOR_SMOOTHING_ALPHA

        if Controller.prev_hand is None:
            sx_s, sy_s = x_raw, y_raw
        else:
            px, py = Controller.prev_hand
            sx_s = px + alpha * (x_raw - px)
            sy_s = py + alpha * (y_raw - py)

        sx_s = max(0, min(sx - 1, sx_s))
        sy_s = max(0, min(sy - 1, sy_s))

        Controller.prev_hand = (sx_s, sy_s)
        return int(sx_s), int(sy_s)

    # ── pinch helpers ────────────────────────────────────

    @staticmethod
    def getpinchylv(hand_result):
        return round((Controller.pinchstartycoord - hand_result.landmark[8].y) * 10, 1)

    @staticmethod
    def getpinchxlv(hand_result):
        return round((hand_result.landmark[8].x - Controller.pinchstartxcoord) * 10, 1)

    @staticmethod
    def pinch_control_init(hand_result):
        Controller.pinchstartxcoord = hand_result.landmark[8].x
        Controller.pinchstartycoord = hand_result.landmark[8].y
        Controller.pinchlv    = 0
        Controller.prevpinchlv = 0
        Controller.framecount  = 0

    @staticmethod
    def pinch_control(hand_result, horizontal_cb, vertical_cb):
        if Controller.framecount == 5:
            Controller.framecount = 0
            Controller.pinchlv = Controller.prevpinchlv
            if Controller.pinchdirectionflag is True:
                horizontal_cb()
            elif Controller.pinchdirectionflag is False:
                vertical_cb()

        lvx = Controller.getpinchxlv(hand_result)
        lvy = Controller.getpinchylv(hand_result)
        thr = config.PINCH_THRESHOLD

        if abs(lvy) > abs(lvx) and abs(lvy) > thr:
            Controller.pinchdirectionflag = False
            if abs(Controller.prevpinchlv - lvy) < thr:
                Controller.framecount += 1
            else:
                Controller.prevpinchlv = lvy
                Controller.framecount  = 0
        elif abs(lvx) > thr:
            Controller.pinchdirectionflag = True
            if abs(Controller.prevpinchlv - lvx) < thr:
                Controller.framecount += 1
            else:
                Controller.prevpinchlv = lvx
                Controller.framecount  = 0

    # ── system actions ───────────────────────────────────

    @staticmethod
    def scrollVertical():
        step = config.SCROLL_STEP
        direction = "up" if Controller.pinchlv > 0.0 else "down"
        pyautogui.scroll(step if Controller.pinchlv > 0.0 else -step)
        log_action(f"Scroll {direction}")

    @staticmethod
    def scrollHorizontal():
        step = config.SCROLL_STEP
        direction = "right" if Controller.pinchlv > 0.0 else "left"
        pyautogui.keyDown('shift')
        pyautogui.keyDown('ctrl')
        pyautogui.scroll(-step if Controller.pinchlv > 0.0 else step)
        pyautogui.keyUp('ctrl')
        pyautogui.keyUp('shift')
        log_action(f"Scroll {direction}")

    @staticmethod
    def changesystembrightness():
        try:
            lv = sbcontrol.get_brightness(display=0)
            lv = lv[0] if isinstance(lv, list) else lv
            lv = lv / 100.0 + Controller.pinchlv / 50.0
            lv = max(0.0, min(1.0, lv))
            direction = "up" if Controller.pinchlv > 0.0 else "down"
            sbcontrol.fade_brightness(int(100 * lv))
            log_action(f"Brightness {direction}")
        except Exception as e:
            log_action(f"Brightness error: {e}")

    @staticmethod
    def changesystemvolume():
        try:
            devices   = AudioUtilities.GetSpeakers()
            interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
            volume    = cast(interface, POINTER(IAudioEndpointVolume))
            lv        = volume.GetMasterVolumeLevelScalar()
            lv        = max(0.0, min(1.0, lv + Controller.pinchlv / 50.0))
            direction = "up" if Controller.pinchlv > 0.0 else "down"
            volume.SetMasterVolumeLevelScalar(lv, None)
            log_action(f"Volume {direction}")
        except Exception as e:
            log_action(f"Volume error: {e}")

    # ── main dispatch ────────────────────────────────────

    @staticmethod
    def handle_controls(gesture: Gest, hand_result):
        x, y = None, None
        if gesture != Gest.PALM:
            x, y = Controller.get_position(hand_result)

        # ── flag resets ──────────────────────────────────
        if gesture != Gest.FIST and Controller.grabflag:
            Controller.grabflag = False
            pyautogui.mouseUp(button="left")
            log_action("Drag end")

        if gesture != Gest.PINCH_MAJOR and Controller.pinchmajorflag:
            Controller.pinchmajorflag = False

        if gesture != Gest.PINCH_MINOR and Controller.pinchminorflag:
            Controller.pinchminorflag = False

        # ── gesture actions ──────────────────────────────
        if gesture == Gest.V_GEST:
            Controller.flag = True
            pyautogui.moveTo(x, y, duration=0.0)

        elif gesture == Gest.FIST:
            if not Controller.grabflag:
                Controller.grabflag = True
                pyautogui.mouseDown(button="left")
                log_action("Drag start")
            pyautogui.moveTo(x, y, duration=0.0)

        elif gesture == Gest.MID and Controller.flag:
            pyautogui.click()
            log_action("Left click")
            Controller.flag = False

        elif gesture == Gest.INDEX and Controller.flag:
            pyautogui.click(button="right")
            log_action("Right click")
            Controller.flag = False

        elif gesture == Gest.TWO_FINGER_CLOSED and Controller.flag:
            pyautogui.doubleClick()
            log_action("Double click")
            Controller.flag = False

        elif gesture == Gest.PINCH_MINOR:
            if not Controller.pinchminorflag:
                Controller.pinch_control_init(hand_result)
                Controller.pinchminorflag = True
            Controller.pinch_control(
                hand_result,
                Controller.scrollHorizontal,
                Controller.scrollVertical,
            )

        elif gesture == Gest.PINCH_MAJOR:
            if not Controller.pinchmajorflag:
                Controller.pinch_control_init(hand_result)
                Controller.pinchmajorflag = True
            Controller.pinch_control(
                hand_result,
                Controller.changesystembrightness,
                Controller.changesystemvolume,
            )
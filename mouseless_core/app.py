import cv2
import mediapipe as mp
import pyautogui
from google.protobuf.json_format import MessageToDict

from .gestures import Gest, HLabel
from .hand_recognition import HandRecog
from .controller import Controller
from . import config
from .modes import ControlMode
from .action_feedback import log_action

mp_drawing = mp.solutions.drawing_utils
mp_hands   = mp.solutions.hands


class GestureController:
    gc_mode  = 0
    cap      = None
    hr_major = None
    hr_minor = None
    dom_hand = True  # True → right hand is major

    def __init__(self):
        print(f"Opening camera index: {config.CAMERA_INDEX}")
        GestureController.gc_mode = 1
        GestureController.cap    = cv2.VideoCapture(config.CAMERA_INDEX)

        if GestureController.cap.isOpened():
            GestureController.cap.set(cv2.CAP_PROP_FRAME_WIDTH,  640)
            GestureController.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            print("Camera ready – 640×480")
        else:
            print("ERROR: Could not open camera.")

        self.prev_one_finger_gesture = None

    @staticmethod
    def classify_hands(results):
        left, right = None, None
        for i in range(len(results.multi_hand_landmarks)):
            try:
                d = MessageToDict(results.multi_handedness[i])
                label = d['classification'][0]['label']
                if label == 'Right':
                    right = results.multi_hand_landmarks[i]
                else:
                    left  = results.multi_hand_landmarks[i]
            except Exception:
                pass
        GestureController.hr_major = right if GestureController.dom_hand else left
        GestureController.hr_minor = left  if GestureController.dom_hand else right

    def start(self):
        handmajor = HandRecog(HLabel.MAJOR)
        handminor = HandRecog(HLabel.MINOR)

        SINGLE_FINGER = {
            Gest.THUMB, Gest.INDEX, Gest.MID, Gest.RING, Gest.PINKY
        }

        with mp_hands.Hands(
            max_num_hands=2,
            model_complexity=0,
            min_detection_confidence=0.2,
            min_tracking_confidence=0.2,
        ) as hands:

            while GestureController.cap.isOpened() and GestureController.gc_mode:
                ok, frame = GestureController.cap.read()
                if not ok:
                    continue

                # pre-process
                frame  = cv2.flip(frame, 1)
                rgb    = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                rgb.flags.writeable = False
                results = hands.process(rgb)
                rgb.flags.writeable = True
                frame = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)

                mode = config.CONTROL_MODE

                if results.multi_hand_landmarks:
                    GestureController.classify_hands(results)
                    handmajor.update_hand_result(GestureController.hr_major)
                    handminor.update_hand_result(GestureController.hr_minor)

                    # ── TWO HAND ──────────────────────────────────
                    if mode == ControlMode.TWO_HAND.value:
                        handmajor.set_finger_state()
                        handminor.set_finger_state()
                        gest = handminor.get_gesture()
                        if gest == Gest.PINCH_MINOR:
                            Controller.handle_controls(gest, handminor.hand_result)
                        else:
                            gest = handmajor.get_gesture()
                            Controller.handle_controls(gest, handmajor.hand_result)

                    # ── ONE HAND ──────────────────────────────────
                    elif mode == ControlMode.ONE_HAND.value:
                        active = GestureController.hr_major or GestureController.hr_minor
                        if active:
                            handmajor.update_hand_result(active)
                            handmajor.set_finger_state()
                            gest = handmajor.get_gesture()
                            Controller.handle_controls(gest, handmajor.hand_result)

                    # ── ONE FINGER ────────────────────────────────
                    elif mode == ControlMode.ONE_FINGER.value:
                        active = GestureController.hr_major or GestureController.hr_minor
                        if active:
                            handmajor.update_hand_result(active)
                            handmajor.set_finger_state()
                            gest = handmajor.get_gesture()
                            is_single = gest in SINGLE_FINGER

                            if gest in (Gest.FIST, Gest.PALM):
                                Controller.handle_controls(Gest.PALM, handmajor.hand_result)
                            elif is_single:
                                Controller.handle_controls(Gest.V_GEST, handmajor.hand_result)
                            else:
                                Controller.handle_controls(Gest.PALM, handmajor.hand_result)

                            # tap-click: FIST → single finger
                            if self.prev_one_finger_gesture == Gest.FIST and is_single:
                                pyautogui.click()
                                log_action("Left click (one-finger tap)")

                            self.prev_one_finger_gesture = gest
                        else:
                            self.prev_one_finger_gesture = None

                    # ── HEAD (future) ─────────────────────────────
                    else:
                        pass

                    # draw landmarks on all modes
                    for lm in results.multi_hand_landmarks:
                        mp_drawing.draw_landmarks(
                            frame, lm, mp_hands.HAND_CONNECTIONS
                        )
                else:
                    Controller.prev_hand = None
                    self.prev_one_finger_gesture = None

                # overlay mode text
                cv2.putText(
                    frame,
                    f"Mode: {mode}  |  press 'q' to stop",
                    (10, 24),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (108, 29, 149),
                    2,
                )
                cv2.imshow(config.WINDOW_TITLE, frame)

                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break

        GestureController.cap.release()
        cv2.destroyAllWindows()
        GestureController.gc_mode = 0
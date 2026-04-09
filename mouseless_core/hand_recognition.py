import math
from .gestures import Gest, HLabel


class HandRecog:
    """Converts raw Mediapipe landmarks into gesture enums."""

    def __init__(self, hand_label: HLabel):
        self.finger        = 0
        self.ori_gesture   = Gest.PALM
        self.prev_gesture  = Gest.PALM
        self.frame_count   = 0
        self.hand_result   = None
        self.hand_label    = hand_label

    def update_hand_result(self, hand_result):
        self.hand_result = hand_result

    # ── distance helpers ────────────────────────────────

    def get_signed_dist(self, point: list[int]) -> float:
        if self.hand_result is None:
            return 0.0
        lm = self.hand_result.landmark
        sign = 1 if lm[point[0]].y < lm[point[1]].y else -1
        dx = lm[point[0]].x - lm[point[1]].x
        dy = lm[point[0]].y - lm[point[1]].y
        return sign * math.sqrt(dx*dx + dy*dy)

    def get_dist(self, point: list[int]) -> float:
        if self.hand_result is None:
            return 0.0
        lm = self.hand_result.landmark
        dx = lm[point[0]].x - lm[point[1]].x
        dy = lm[point[0]].y - lm[point[1]].y
        return math.sqrt(dx*dx + dy*dy)

    def get_dz(self, point: list[int]) -> float:
        if self.hand_result is None:
            return 0.0
        lm = self.hand_result.landmark
        return abs(lm[point[0]].z - lm[point[1]].z)

    # ── finger state ────────────────────────────────────

    def set_finger_state(self):
        if self.hand_result is None:
            return
        points = [[8,5,0], [12,9,0], [16,13,0], [20,17,0]]
        self.finger = 0
        for pt in points:
            d1 = self.get_signed_dist(pt[:2])
            d2 = self.get_signed_dist(pt[1:])
            try:
                ratio = round(d1 / d2, 1)
            except ZeroDivisionError:
                ratio = round(d1 / 0.01, 1)
            self.finger = (self.finger << 1) | (1 if ratio > 0.5 else 0)

    # ── gesture recognition (debounced over 5 frames) ───

    def get_gesture(self) -> Gest:
        if self.hand_result is None:
            return Gest.PALM

        current = Gest.PALM

        # Pinch detection
        if self.finger in [Gest.LAST3, Gest.LAST4] and self.get_dist([8,4]) < 0.05:
            current = (Gest.PINCH_MINOR
                       if self.hand_label == HLabel.MINOR
                       else Gest.PINCH_MAJOR)

        # Two-finger gestures
        elif self.finger == Gest.FIRST2:
            d1 = self.get_dist([8, 12])
            d2 = self.get_dist([5, 9])
            ratio = d1 / d2 if d2 != 0 else 0
            if ratio > 1.7:
                current = Gest.V_GEST
            elif self.get_dz([8, 12]) < 0.1:
                current = Gest.TWO_FINGER_CLOSED
            else:
                current = Gest.MID

        else:
            current = Gest(self.finger) if self.finger in Gest._value2member_map_ else Gest.PALM

        # Debounce: confirm gesture after 5 consistent frames
        if current == self.prev_gesture:
            self.frame_count += 1
        else:
            self.frame_count = 0
        self.prev_gesture = current

        if self.frame_count > 4:
            self.ori_gesture = current

        return self.ori_gesture
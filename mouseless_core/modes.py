from enum import Enum


class ControlMode(str, Enum):
    TWO_HAND   = "two_hand"
    ONE_HAND   = "one_hand"
    ONE_FINGER = "one_finger"
    HEAD       = "head"        # Coming soon


MODE_LABELS = {
    ControlMode.TWO_HAND.value:   "Two Hands (Standard)",
    ControlMode.ONE_HAND.value:   "One Hand",
    ControlMode.ONE_FINGER.value: "One Finger (Experimental)",
    ControlMode.HEAD.value:       "Head Control (Coming Soon)",
}

VALID_MODE_VALUES = {m.value for m in ControlMode}
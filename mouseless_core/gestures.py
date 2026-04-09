from enum import IntEnum


class Gest(IntEnum):
    # Binary encoded finger states
    FIST  = 0
    PINKY = 1
    RING  = 2
    MID   = 4
    LAST3 = 7
    INDEX = 8
    FIRST2         = 12
    LAST4          = 15
    THUMB          = 16
    PALM           = 31

    # Compound gestures
    V_GEST             = 33
    TWO_FINGER_CLOSED  = 34
    PINCH_MAJOR        = 35
    PINCH_MINOR        = 36


class HLabel(IntEnum):
    MINOR = 0   # non-dominant hand
    MAJOR = 1   # dominant hand
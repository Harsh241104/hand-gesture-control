from enum import Enum
from math import hypot
from typing import Sequence


class Gesture(str, Enum):
    MOVE = "move"
    LEFT_CLICK = "click"
    RIGHT_CLICK = "right_click"
    DOUBLE_CLICK = "double_click"
    DRAG = "drag"
    NONE = "none"


def classify_gesture(
    fingers: Sequence[int], landmarks: Sequence[Sequence[int]]
) -> Gesture:
    if len(landmarks) < 21:
        return Gesture.NONE

    thumb_tip = landmarks[4][1:3]
    index_tip = landmarks[8][1:3]
    middle_tip = landmarks[12][1:3]

    thumb_index_distance = hypot(
        thumb_tip[0] - index_tip[0], thumb_tip[1] - index_tip[1]
    )
    thumb_middle_distance = hypot(
        thumb_tip[0] - middle_tip[0], thumb_tip[1] - middle_tip[1]
    )

    if fingers == [1, 1, 0, 0, 0]:
        return Gesture.LEFT_CLICK if thumb_index_distance < 50 else Gesture.MOVE
    if fingers == [1, 0, 1, 0, 0]:
        return Gesture.RIGHT_CLICK if thumb_middle_distance < 50 else Gesture.MOVE
    if fingers == [1, 1, 1, 0, 0]:
        return Gesture.DOUBLE_CLICK
    if fingers == [1, 1, 1, 1, 0]:
        return Gesture.DRAG
    if fingers in ([1, 0, 0, 0, 0], [0, 1, 0, 0, 0]):
        return Gesture.MOVE
    return Gesture.NONE

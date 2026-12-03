import unittest

from hand_gesture_control.gestures import Gesture, classify_gesture


def make_landmarks(
    thumb: tuple[int, int],
    index: tuple[int, int],
    middle: tuple[int, int],
) -> list[list[int]]:
    landmarks = [[landmark_id, 0, 0] for landmark_id in range(21)]
    for landmark_id, point in ((4, thumb), (8, index), (12, middle)):
        landmarks[landmark_id] = [landmark_id, *point]
    return landmarks


class ClassifyGestureTests(unittest.TestCase):
    def test_close_thumb_and_index_is_left_click(self) -> None:
        landmarks = make_landmarks((0, 0), (49, 0), (100, 100))

        self.assertEqual(
            classify_gesture([1, 1, 0, 0, 0], landmarks),
            Gesture.LEFT_CLICK,
        )

    def test_thumb_and_index_at_threshold_is_move(self) -> None:
        landmarks = make_landmarks((0, 0), (50, 0), (100, 100))

        self.assertEqual(
            classify_gesture([1, 1, 0, 0, 0], landmarks),
            Gesture.MOVE,
        )

    def test_close_thumb_and_middle_is_right_click(self) -> None:
        landmarks = make_landmarks((0, 0), (100, 100), (0, 49))

        self.assertEqual(
            classify_gesture([1, 0, 1, 0, 0], landmarks),
            Gesture.RIGHT_CLICK,
        )

    def test_other_supported_poses(self) -> None:
        landmarks = make_landmarks((0, 0), (100, 100), (200, 200))

        cases = (
            ([1, 1, 1, 0, 0], Gesture.DOUBLE_CLICK),
            ([1, 1, 1, 1, 0], Gesture.DRAG),
            ([0, 1, 0, 0, 0], Gesture.MOVE),
            ([0, 0, 0, 0, 0], Gesture.NONE),
        )
        for fingers, expected in cases:
            with self.subTest(fingers=fingers):
                self.assertEqual(classify_gesture(fingers, landmarks), expected)

    def test_incomplete_landmarks_return_none(self) -> None:
        self.assertEqual(
            classify_gesture([1, 1, 0, 0, 0], [[0, 0, 0]] * 20),
            Gesture.NONE,
        )


if __name__ == "__main__":
    unittest.main()

import unittest
from unittest.mock import patch

from hand_gesture_control.gestures import Gesture
from hand_gesture_control.mouse_controller import MouseController


class MouseControllerTests(unittest.TestCase):
    @patch("hand_gesture_control.mouse_controller.pyautogui.moveTo")
    def test_move_scales_and_smooths_coordinates(self, move_to) -> None:
        controller = MouseController(screen_width=1920, screen_height=1080)

        position = controller.perform(Gesture.MOVE, 320, 240, sensitivity=2)

        self.assertEqual(position, (480.0, 270.0))
        move_to.assert_called_once_with(480.0, 270.0)

    @patch("hand_gesture_control.mouse_controller.pyautogui.mouseUp")
    @patch("hand_gesture_control.mouse_controller.pyautogui.mouseDown")
    @patch("hand_gesture_control.mouse_controller.pyautogui.moveTo")
    def test_drag_holds_button_until_released(
        self, move_to, mouse_down, mouse_up
    ) -> None:
        controller = MouseController(screen_width=1920, screen_height=1080)

        controller.perform(Gesture.DRAG, 320, 240, sensitivity=2)
        controller.perform(Gesture.DRAG, 320, 240, sensitivity=2)
        controller.release_drag()
        controller.release_drag()

        self.assertEqual(mouse_down.call_count, 1)
        self.assertEqual(mouse_up.call_count, 1)
        self.assertEqual(move_to.call_count, 2)


if __name__ == "__main__":
    unittest.main()

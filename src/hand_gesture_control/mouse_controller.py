import time

import pyautogui

from .gestures import Gesture


class MouseController:
    def __init__(self, screen_width: int, screen_height: int) -> None:
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.previous_x = 0.0
        self.previous_y = 0.0
        self.is_dragging = False
        self.last_click_time = 0.0

    def perform(
        self, gesture: Gesture, x: int, y: int, sensitivity: float
    ) -> tuple[float, float]:
        if gesture in (Gesture.MOVE, Gesture.DRAG):
            if gesture is Gesture.DRAG and not self.is_dragging:
                pyautogui.mouseDown()
                self.is_dragging = True
            return self._move_pointer(x, y, sensitivity)

        if gesture is Gesture.LEFT_CLICK:
            current_time = time.time()
            if current_time - self.last_click_time < 0.5:
                pyautogui.doubleClick()
                self.last_click_time = 0
            else:
                pyautogui.click()
                self.last_click_time = current_time
        elif gesture is Gesture.RIGHT_CLICK:
            pyautogui.rightClick()
        elif gesture is Gesture.DOUBLE_CLICK:
            pyautogui.doubleClick()

        return self.previous_x, self.previous_y

    def release_drag(self) -> None:
        if self.is_dragging:
            pyautogui.mouseUp()
            self.is_dragging = False

    def _move_pointer(self, x: int, y: int, sensitivity: float) -> tuple[float, float]:
        target_x = int((x - 100) * self.screen_width / 440)
        target_y = int((y - 100) * self.screen_height / 280)

        current_x = self.previous_x + (target_x - self.previous_x) / sensitivity
        current_y = self.previous_y + (target_y - self.previous_y) / sensitivity

        pyautogui.moveTo(current_x, current_y)
        self.previous_x, self.previous_y = current_x, current_y
        return self.previous_x, self.previous_y

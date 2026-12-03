import threading
import time
import tkinter as tk
from tkinter import ttk

import cv2
import pyautogui

from .detector import HandDetector
from .gestures import Gesture, classify_gesture
from .mouse_controller import MouseController


class HandGestureApp:
    def __init__(self) -> None:
        self.cap = cv2.VideoCapture(0)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        self.detector = HandDetector(max_hands=1)
        screen_width, screen_height = pyautogui.size()
        self.mouse_controller = MouseController(screen_width, screen_height)
        self.previous_frame_time = 0.0
        self.running = False
        self.gesture_thread: threading.Thread | None = None
        self._create_gui()

    def _create_gui(self) -> None:
        self.root = tk.Tk()
        self.root.title("Hand Gesture Control")
        self.root.geometry("400x300")

        style = ttk.Style()
        style.theme_use("clam")

        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        title_label = ttk.Label(
            main_frame,
            text="Hand Gesture Control",
            font=("Arial", 16, "bold"),
        )
        title_label.grid(row=0, column=0, columnspan=2, pady=10)

        self.status_var = tk.StringVar(value="Status: Stopped")
        ttk.Label(main_frame, textvariable=self.status_var).grid(
            row=1, column=0, columnspan=2, pady=5
        )

        self.gesture_var = tk.StringVar(value="Gesture: None")
        ttk.Label(main_frame, textvariable=self.gesture_var).grid(
            row=2, column=0, columnspan=2, pady=5
        )

        self.fps_var = tk.StringVar(value="FPS: 0")
        ttk.Label(main_frame, textvariable=self.fps_var).grid(
            row=3, column=0, columnspan=2, pady=5
        )

        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=4, column=0, columnspan=2, pady=20)

        self.start_button = ttk.Button(
            button_frame, text="Start", command=self.start_gesture_control
        )
        self.start_button.grid(row=0, column=0, padx=5)

        self.stop_button = ttk.Button(
            button_frame,
            text="Stop",
            command=self.stop_gesture_control,
            state="disabled",
        )
        self.stop_button.grid(row=0, column=1, padx=5)

        settings_frame = ttk.LabelFrame(main_frame, text="Settings", padding="10")
        settings_frame.grid(row=5, column=0, columnspan=2, pady=10, sticky=(tk.W, tk.E))

        ttk.Label(settings_frame, text="Sensitivity:").grid(
            row=0, column=0, sticky=tk.W
        )
        self.sensitivity_var = tk.DoubleVar(value=7.0)
        sensitivity_scale = ttk.Scale(
            settings_frame,
            from_=1,
            to=15,
            variable=self.sensitivity_var,
            orient=tk.HORIZONTAL,
        )
        sensitivity_scale.grid(row=0, column=1, padx=10, sticky=(tk.W, tk.E))

        instructions = (
            "Gesture Guide:\n"
            "Index only - Move cursor\n"
            "Thumb + Index (close) - Left click\n"
            "Thumb + Middle (close) - Right click\n"
            "Thumb + Index + Middle - Double click\n"
            "Four fingers - Drag and drop"
        )
        ttk.Label(
            main_frame, text=instructions, font=("Arial", 9), justify=tk.LEFT
        ).grid(row=6, column=0, columnspan=2, pady=10)

        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        settings_frame.columnconfigure(1, weight=1)

    def gesture_control_loop(self) -> None:
        while self.running:
            success, image = self.cap.read()
            if not success:
                break

            image = self.detector.find_hands(image)
            landmarks, _ = self.detector.find_position(image)

            if landmarks:
                x, y = landmarks[8][1:]
                gesture = classify_gesture(self.detector.fingers_up(), landmarks)
                self.gesture_var.set(f"Gesture: {gesture.value}")
                self.mouse_controller.perform(
                    gesture,
                    x,
                    y,
                    self.sensitivity_var.get(),
                )

                if gesture in (
                    Gesture.LEFT_CLICK,
                    Gesture.RIGHT_CLICK,
                    Gesture.DOUBLE_CLICK,
                    Gesture.DRAG,
                ):
                    cv2.circle(image, (x, y), 15, (0, 255, 0), cv2.FILLED)
            else:
                self.mouse_controller.release_drag()
                self.gesture_var.set("Gesture: None")

            current_frame_time = time.time()
            elapsed = current_frame_time - self.previous_frame_time
            if elapsed > 0:
                self.fps_var.set(f"FPS: {int(1 / elapsed)}")
            self.previous_frame_time = current_frame_time

            cv2.rectangle(image, (100, 100), (540, 380), (255, 0, 255), 2)
            cv2.imshow("Hand Gesture Control", image)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

        cv2.destroyAllWindows()

    def start_gesture_control(self) -> None:
        self.running = True
        self.status_var.set("Status: Running")
        self.start_button.config(state="disabled")
        self.stop_button.config(state="normal")

        self.gesture_thread = threading.Thread(
            target=self.gesture_control_loop, daemon=True
        )
        self.gesture_thread.start()

    def stop_gesture_control(self) -> None:
        self.running = False
        self.status_var.set("Status: Stopped")
        self.start_button.config(state="normal")
        self.stop_button.config(state="disabled")
        self.mouse_controller.release_drag()

    def run(self) -> None:
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.root.mainloop()

    def on_closing(self) -> None:
        self.stop_gesture_control()
        self.cap.release()
        self.detector.close()
        self.root.destroy()


def main() -> None:
    HandGestureApp().run()

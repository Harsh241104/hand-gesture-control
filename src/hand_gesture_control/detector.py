import math
import urllib.request
from pathlib import Path
from typing import Any

import cv2
import mediapipe as mp
from mediapipe.tasks.python import BaseOptions, vision

MODEL_URL = (
    "https://storage.googleapis.com/mediapipe-models/hand_landmarker/"
    "hand_landmarker/float16/latest/hand_landmarker.task"
)


class HandDetector:
    TIP_IDS = (4, 8, 12, 16, 20)
    CONNECTIONS = (
        (0, 1),
        (1, 2),
        (2, 3),
        (3, 4),
        (0, 5),
        (5, 6),
        (6, 7),
        (7, 8),
        (5, 9),
        (9, 10),
        (10, 11),
        (11, 12),
        (9, 13),
        (13, 14),
        (14, 15),
        (15, 16),
        (13, 17),
        (17, 18),
        (18, 19),
        (19, 20),
        (0, 17),
    )

    def __init__(
        self,
        max_hands: int = 2,
        detection_confidence: float = 0.5,
        tracking_confidence: float = 0.5,
    ) -> None:
        model_path = self._get_model_path()
        options = vision.HandLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=str(model_path)),
            num_hands=max_hands,
            min_hand_detection_confidence=detection_confidence,
            min_hand_presence_confidence=detection_confidence,
            min_tracking_confidence=tracking_confidence,
        )
        self.hands = vision.HandLandmarker.create_from_options(options)
        self.results: Any = None
        self.landmarks: list[list[int]] = []

    @staticmethod
    def _get_model_path() -> Path:
        model_path = Path.home() / ".mediapipe" / "hand_landmarker.task"
        model_path.parent.mkdir(parents=True, exist_ok=True)

        if not model_path.exists():
            print(f"Downloading hand landmarker model to {model_path}...")
            urllib.request.urlretrieve(MODEL_URL, model_path)
            print("Model downloaded successfully.")

        return model_path

    def find_hands(self, image: Any, draw: bool = True) -> Any:
        image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=image_rgb)
        self.results = self.hands.detect(mp_image)

        if draw and self.results.hand_landmarks:
            height, width = image.shape[:2]
            for hand_landmarks in self.results.hand_landmarks:
                for landmark in hand_landmarks:
                    x = int(landmark.x * width)
                    y = int(landmark.y * height)
                    cv2.circle(image, (x, y), 5, (0, 0, 255), -1)

                for start, end in self.CONNECTIONS:
                    start_landmark = hand_landmarks[start]
                    end_landmark = hand_landmarks[end]
                    start_point = (
                        int(start_landmark.x * width),
                        int(start_landmark.y * height),
                    )
                    end_point = (
                        int(end_landmark.x * width),
                        int(end_landmark.y * height),
                    )
                    cv2.line(image, start_point, end_point, (0, 255, 0), 2)

        return image

    def find_position(
        self, image: Any, hand_no: int = 0, draw: bool = True
    ) -> tuple[list[list[int]], tuple[int, int, int, int] | None]:
        self.landmarks = []

        if (
            self.results is None
            or not self.results.hand_landmarks
            or len(self.results.hand_landmarks) <= hand_no
        ):
            return self.landmarks, None

        hand_landmarks = self.results.hand_landmarks[hand_no]
        height, width = image.shape[:2]
        for landmark_id, landmark in enumerate(hand_landmarks):
            x = int(landmark.x * width)
            y = int(landmark.y * height)
            self.landmarks.append([landmark_id, x, y])
            if draw:
                cv2.circle(image, (x, y), 5, (255, 0, 255), cv2.FILLED)

        x_values = [landmark[1] for landmark in self.landmarks]
        y_values = [landmark[2] for landmark in self.landmarks]
        bounds = (
            min(x_values),
            min(y_values),
            max(x_values),
            max(y_values),
        )

        if draw:
            xmin, ymin, xmax, ymax = bounds
            cv2.rectangle(
                image,
                (xmin - 20, ymin - 20),
                (xmax + 20, ymax + 20),
                (0, 255, 0),
                2,
            )

        return self.landmarks, bounds

    def fingers_up(self) -> list[int]:
        if len(self.landmarks) < 21:
            return []

        fingers = [
            int(
                self.landmarks[self.TIP_IDS[0]][1]
                > self.landmarks[self.TIP_IDS[0] - 1][1]
            )
        ]
        for tip_id in self.TIP_IDS[1:]:
            fingers.append(
                int(self.landmarks[tip_id][2] < self.landmarks[tip_id - 2][2])
            )

        return fingers

    def find_distance(
        self,
        point_one: int,
        point_two: int,
        image: Any,
        draw: bool = True,
        radius: int = 15,
        thickness: int = 3,
    ) -> tuple[float, Any, list[int]]:
        x1, y1 = self.landmarks[point_one][1:]
        x2, y2 = self.landmarks[point_two][1:]
        center_x, center_y = (x1 + x2) // 2, (y1 + y2) // 2

        if draw:
            cv2.line(image, (x1, y1), (x2, y2), (255, 0, 255), thickness)
            cv2.circle(image, (x1, y1), radius, (255, 0, 255), cv2.FILLED)
            cv2.circle(image, (x2, y2), radius, (255, 0, 255), cv2.FILLED)
            cv2.circle(image, (center_x, center_y), radius, (0, 0, 255), cv2.FILLED)

        distance = math.hypot(x2 - x1, y2 - y1)
        points = [x1, y1, x2, y2, center_x, center_y]
        return distance, image, points

    def close(self) -> None:
        self.hands.close()

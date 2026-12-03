# Architecture

The application is a small desktop program organized as a Python package. Each module has a focused responsibility, with `app.py` coordinating the runtime.

## Repository layout

```text
hand gesture/
├── .github/
│   └── workflows/
│       └── ci.yml
├── docs/
│   ├── images/
│   │   ├── control-flow.svg
│   │   └── gesture-guide.svg
│   └── architecture.md
├── src/
│   └── hand_gesture_control/
│       ├── __init__.py
│       ├── __main__.py
│       ├── app.py
│       ├── detector.py
│       ├── gestures.py
│       └── mouse_controller.py
├── tests/
│   ├── test_gestures.py
│   └── test_mouse_controller.py
├── .editorconfig
├── .gitignore
├── CONTRIBUTING.md
├── LICENSE
├── pyproject.toml
└── README.md
```

## Module responsibilities

- **`app.py`** creates the Tkinter control window and camera, runs the frame loop, and coordinates tracking, gesture recognition, and mouse actions.
- **`detector.py`** wraps the MediaPipe Tasks hand landmarker. It downloads and caches the model under the user's `.mediapipe` directory, detects hand landmarks, draws the overlay, and derives the five finger states.
- **`gestures.py`** contains the pure gesture classifier. It maps a finger-state vector and landmark positions to a `Gesture` enum; it has no camera, UI, or mouse side effects.
- **`mouse_controller.py`** translates gestures into PyAutoGUI operations and applies pointer smoothing. This keeps system input side effects out of the classifier and UI code.
- **`__main__.py`** supports `python -m hand_gesture_control`.
- **`pyproject.toml`** defines package metadata, runtime and development dependencies, and the installed `hand-gesture-control` command.
- **`tests/`** verifies gesture classification without requiring a webcam or generating mouse input.
- **`.github/workflows/ci.yml`** runs tests, lint, and formatting checks for pushes and pull requests.
- **`.editorconfig`** keeps whitespace and newline conventions consistent across editors.

## Runtime flow

![Camera-to-mouse processing flow](images/control-flow.svg)

1. `python -m hand_gesture_control` calls `app.main()`.
2. `HandGestureApp` initializes the webcam, MediaPipe detector, mouse controller, and Tkinter UI.
3. The **Start** action launches the camera-processing loop on a worker thread.
4. Each camera frame is processed by `HandDetector`, which returns 21 image-coordinate landmarks and a five-element finger-state vector.
5. `classify_gesture()` returns a `Gesture` value. The app displays it and passes it with the index-tip position and sensitivity to `MouseController`.
6. `MouseController` maps the gesture to PyAutoGUI pointer, click, and drag operations.
7. When the loop ends, OpenCV windows are closed. Closing the app releases the camera and MediaPipe task.

## Gesture classification

The finger-state vector is ordered thumb, index, middle, ring, pinky; `1` means extended. The classifier uses exact vector matches for the supported poses. When thumb-and-index or thumb-and-middle poses are detected, Euclidean distance between the corresponding tips selects click versus pointer movement; the threshold is 50 pixels in the camera image.

| Finger states / condition | Result |
| --- | --- |
| Thumb + index up, tips under 50 pixels apart | Left-click |
| Thumb + index up, tips at least 50 pixels apart | Move |
| Thumb + middle up, tips under 50 pixels apart | Right-click |
| Thumb + middle up, tips at least 50 pixels apart | Move |
| Thumb + index + middle up | Double-click |
| Thumb + index + middle + ring up | Drag |
| Thumb alone or index alone | Move |
| Other poses or fewer than 21 landmarks | No action |

These are geometric heuristics, not a trained gesture-recognition model.
The thumb-up check is based on horizontal landmark positions; the documented poses assume the palm faces the camera with the thumb on the right side of the image.

## Runtime constraints

- The camera loop runs on a background thread; it currently updates Tkinter variables from that worker.
- The default camera device is index `0`, configured for 640 × 480 capture.
- The MediaPipe model is downloaded on first use and cached outside the repository.
- PyAutoGUI actions affect the active desktop. There is no dry-run mode.

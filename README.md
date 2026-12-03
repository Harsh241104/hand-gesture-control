# Hand Gesture Mouse Control

Control your desktop mouse with hand poses captured by a webcam. OpenCV reads the camera, MediaPipe tracks hand landmarks, and PyAutoGUI performs the corresponding pointer actions.

![Supported hand gestures](docs/images/gesture-guide.svg)

## Features

- Pointer movement with adjustable smoothing.
- Left-click, right-click, double-click, and drag gestures.
- Tkinter control window and live OpenCV camera preview.
- MediaPipe model cached in your user profile after its first download.

## Requirements

- Python 3.10 or newer
- A webcam
- Windows, macOS, or Linux desktop session
- Internet access the first time the hand-landmarker model is needed

Tkinter must be available in your Python installation. Camera access and desktop mouse-control permissions must be enabled for your operating system.

## Install

From the repository root, create and activate a virtual environment:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

For macOS/Linux, activate the environment with:

```bash
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

## Run

```bash
python -m hand_gesture_control
```

Or use the installed command:

```bash
hand-gesture-control
```

Click **Start** to enable control and **Stop** to disable it. The camera preview opens in a separate window; press `q` while that window is focused to close the preview.

> **Caution:** These gestures control the real system pointer and can click or drag. Try them in a safe, non-destructive window first.

## Gestures

Finger states are listed in this order: **thumb, index, middle, ring, pinky**. `Up` means the detector considers a finger extended.

| Action | Pose |
| --- | --- |
| Move | Index up, or thumb and index up with their tips apart |
| Left-click | Thumb and index up, tips less than 50 camera pixels apart |
| Right-click | Thumb and middle up, tips less than 50 camera pixels apart |
| Double-click | Thumb, index, and middle up |
| Drag | Thumb, index, middle, and ring up |

Keep your hand inside the purple guide rectangle in the camera preview. Adjust pointer smoothing with the **Sensitivity** slider.

![Camera-to-mouse processing flow](docs/images/control-flow.svg)

## Development

Run the unit tests:

```bash
python -m unittest discover -s tests
```

The project uses a `src/` layout and setuptools metadata in `pyproject.toml`. See [docs/architecture.md](docs/architecture.md) for module responsibilities and runtime flow.

## Troubleshooting

- **No camera image:** Check operating-system camera permissions and close other apps using the webcam.
- **Hand tracking does not initialize:** On first run, verify internet access so MediaPipe can download the model to `%USERPROFILE%\.mediapipe\hand_landmarker.task` (Windows) or `~/.mediapipe/hand_landmarker.task` (macOS/Linux).
- **Poor tracking:** Improve lighting, keep your hand in frame, and reduce visual clutter behind it.
- **Pointer movement is jumpy:** Increase **Sensitivity** to apply more smoothing.

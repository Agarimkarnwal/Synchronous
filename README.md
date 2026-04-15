# 🖐️ Gesture Volume Controller

A real-time, gesture-based Windows system volume controller built with Python, OpenCV, and MediaPipe.

## Features

| Gesture | Action |
|---|---|
| 🤏 Thumb + Index spread | Live volume slider (continuous) |
| ✌️ V-sign (index + middle up) | Play / Pause media |
| 👊 Fist | Mute toggle |
| 👍 Thumbs Up | Next track |
| 👎 Thumbs Down | Previous track |

## Requirements

- Python 3.10+
- Windows (pycaw for volume control)
- Webcam

## Setup

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Download the MediaPipe hand landmark model
curl -L -o hand_landmarker.task https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task

# 3. Run
python main.py
```

Press `q` to quit.

## Architecture

```
gesture_volume/
├── main.py              # App orchestrator + main loop
├── hand_tracker.py      # MediaPipe HandLandmarker wrapper
├── volume_controller.py # pycaw Windows volume API wrapper
├── gesture_mapper.py    # Thumb-index distance → volume (smoothed)
├── hud_renderer.py      # OpenCV HUD overlays
└── requirements.txt
```

## macOS / Linux

Volume control falls back gracefully to `osascript` (macOS) or `pactl` (Linux). Media keys use Windows VK codes via ctypes — on other platforms, install and use the `keyboard` library instead.

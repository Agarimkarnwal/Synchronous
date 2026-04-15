# AI System Context: Gesture-Based Media Controller

## Overview
This repository contains a modular, object-oriented Python application that enables real-time hand-gesture control over Windows system volume and media playback. It leverages computer vision via MediaPipe for tracking hand landmarks and custom Python integration with Windows APIs for robust playback controls.

## File & Module Architecture

### 1. `main.py` (Core Orchestrator)
- **Role**: Entry point of the application. Owns the OpenCV capture loop and orchestrates all other modules.
- **Key Logic**: 
  - Retrieves frames (`cv2.VideoCapture`).
  - Passes frames to `HandTracker`.
  - Determines gesture type using the `App.__detect_gesture()` heuristic logic.
  - Implements state management for Discrete Gestures (Locking the volume slider when a media gesture is detected to prevent accidental volume shifts).
  - Triggers contextual actions via `WindowManager` and `MediaCommandExecutor`.

### 2. `hand_tracker.py` (Vision Module)
- **Role**: Wraps the updated `mediapipe.tasks.vision.HandLandmarker` API.
- **Key Logic**:
  - Initializes a highly optimized TensorFlow Lite model (`hand_landmarker.task`) for CPU inference.
  - Converts OpenCV BGR images to MediaPipe RGB Image formats.
  - Returns a mapped list of `(x, y)` pixel coordinates representing 21 anatomical landmarks on a single hand.

### 3. `volume_controller.py` (Audio Integration)
- **Role**: Manipulates the Windows Master Audio stream.
- **Key Logic**:
  - Utilizes `pycaw` (Python Core Audio Windows) paired with `comtypes`.
  - Binds to the system's `IAudioEndpointVolume` interface.
  - Receives normalized scalars (0.0 to 1.0) and translates them into the logarithmic dB scale expected by the Windows audio engine.

### 4. `gesture_mapper.py` (Mathematics & Calibration)
- **Role**: Translates physical hand dimensions into smooth application values.
- **Key Logic**:
  - Extracts coordinates for the Thumb Tip (Landmark 4) and Index Tip (Landmark 8).
  - Calculates Euclidean distance (`math.hypot`).
  - Normalizes distance across configurable `min_dist` and `max_dist` boundaries into a percentage.
  - Maintains an internal `collections.deque` and applies a Rolling Average filter to eliminate jitter, ensuring smooth volume sliding.

### 5. `hud_renderer.py` (UI/UX Graphics)
- **Role**: Manages all visual feedback laid over the OpenCV webcam feed.
- **Key Logic**:
  - Takes raw data (FPS, Volume, Target locations) and renders graphical components using `cv2.line`, `cv2.putText`, and `cv2.rectangle`.
  - Renders a responsive progress bar mirroring the current volume.
  - Uses specific conditional colors (e.g., lines turning green when hand gestures are activated).

### 6. `window_manager.py` (Application Routing)
- **Role**: Manages Windows OS-level application focus.
- **Key Logic**:
  - Uses `pygetwindow`.
  - Prioritizes target applications (Spotify, Chrome, YouTube tabs).
  - Contains `win32gui` logic to force targeted windows to the foreground, bypassing default Windows background input blocking, which is required for browser-based media consumption.

### 7. `media_command_executor.py` (Execution Strategies)
- **Role**: The strategy module for sending keybinds.
- **Key Logic**:
  - Provides dual-strategy execution. If `YouTube` is forcefully focused, it sends contextually aware simulated keyboard presses using `pynput` (e.g., `Space` to play).
  - Has a lower-level native OS fallback built via Python `ctypes`, accessing the Windows user32 library to execute `MapVirtualKeyW` and `SendInput` routines containing `VK_MEDIA_PLAY_PAUSE` alongside specific `KEYEVENTF_EXTENDEDKEY` flags.

## Heuristic Gesture Detection Logic

The application classifies gestures entirely based on geometric heuristics rather than ML classification to guarantee <5ms response latency:

- **Thumb-Up/Down Classification**: Tip of the thumb is evaluated against its Metacarpophalangeal Joint (Landmark 2). Handedness (Left vs Right) is determined dynamically via palm horizontal orientation.
- **Mute (Fist)**: Checks that all four finger tips are resting below their proximal interphalangeal joints, combined with an intersecting thumb location.
- **Play/Pause (V-Sign)**: Validates exactly two fingers (Index, Middle) extended exclusively.

## External Dependencies
*   `opencv-python` - Webcam IO and rendering.
*   `mediapipe` - High-speed CV inference endpoint.
*   `pycaw` - WASAPI volume controls.
*   `pygetwindow` - OS Window Focus.
*   `pynput` - High-level Key mappings.

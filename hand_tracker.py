import cv2
import mediapipe as mp
import numpy as np
import os

class HandTracker:
    """Wraps MediaPipe Tasks HandLandmarker to detect and draw hand landmarks."""

    # Connections between landmarks to draw the hand skeleton
    HAND_CONNECTIONS = [
        (0,1),(1,2),(2,3),(3,4),       # thumb
        (0,5),(5,6),(6,7),(7,8),       # index
        (0,9),(9,10),(10,11),(11,12),   # middle
        (0,13),(13,14),(14,15),(15,16), # ring
        (0,17),(17,18),(18,19),(19,20), # pinky
        (5,9),(9,13),(13,17),           # palm
    ]

    def __init__(self, max_hands: int = 1, detection_confidence: float = 0.75, tracking_confidence: float = 0.75):
        """Initializes the MediaPipe HandLandmarker task."""
        # Locate model file relative to this script
        model_path = os.path.join(os.path.dirname(__file__), "hand_landmarker.task")

        BaseOptions = mp.tasks.BaseOptions
        HandLandmarker = mp.tasks.vision.HandLandmarker
        HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
        RunningMode = mp.tasks.vision.RunningMode

        options = HandLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=model_path),
            running_mode=RunningMode.VIDEO,
            num_hands=max_hands,
            min_hand_detection_confidence=detection_confidence,
            min_hand_presence_confidence=detection_confidence,
            min_tracking_confidence=tracking_confidence,
        )
        self.__mp_hands = HandLandmarker.create_from_options(options)
        self.__timestamp_ms = 0
        self.__prev_landmarks = None

    def find_landmarks(self, frame: np.ndarray) -> tuple[list[tuple[int, int]] | None, dict[int, float]]:
        """
        Detects hand landmarks and computes velocity (normalized pixels-per-frame).
        Returns (landmarks, velocity_map).
        """
        cv2.flip(frame, 1, frame)  # in-place mirror
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)

        self.__timestamp_ms += 33  # ~30 FPS synthetic timestamp
        result = self.__mp_hands.detect_for_video(mp_image, self.__timestamp_ms)

        landmarks = None
        velocity_map = {}

        if result.hand_landmarks:
            h, w = frame.shape[:2]
            landmarks = [(int(lm.x * w), int(lm.y * h)) for lm in result.hand_landmarks[0]]
            
            # Compute velocities if we have previous context
            if self.__prev_landmarks and len(self.__prev_landmarks) == len(landmarks):
                for i in range(len(landmarks)):
                    p1 = np.array(self.__prev_landmarks[i])
                    p2 = np.array(landmarks[i])
                    # Euclidean distance in pixels
                    dist = np.linalg.norm(p2 - p1)
                    # Normalize velocity: 0.0 (still) to 1.0 (very fast, ~50+ pixels/frame)
                    # 50 pixels is a decent threshold for 'maximum glow'
                    velocity_map[i] = min(1.0, dist / 50.0)
            
            self.__prev_landmarks = landmarks
        else:
            self.__prev_landmarks = None

        return landmarks, velocity_map

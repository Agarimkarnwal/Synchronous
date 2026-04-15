import math
import numpy as np
from collections import deque
import config

class GestureMapper:
    """
    Handles math for gesture interpretation:
    - Volume Slider (Thumb-Index Distance)
    - Pinch (Micro-Volume adjustments)
    - Swipes (Track navigation)
    """

    def __init__(self, min_dist=20, max_dist=200, smoothing=5):
        # Slider state
        self.min_dist = min_dist
        self.max_dist = max_dist
        self.__vol_buffer = deque(maxlen=smoothing)
        self.last_vol = 0.0
        self.last_dist = 0.0

        # Pinch state
        self.last_pinch_dist = 0.0
        
        # Swipe state
        self.swipe_buffer = deque(maxlen=config.SWIPE_WINDOW)
        self.swipe_cooldown_counter = 0

    def process(self, landmarks):
        """Processes landmarks to return current volume level and detected events."""
        if not landmarks:
            return self.last_vol, None

        # 1. Update Cooldowns
        if self.swipe_cooldown_counter > 0:
            self.swipe_cooldown_counter -= 1

        # ── 1. Linear Volume Slider ──────────────────────────
        thumb_tip = landmarks[4]
        index_tip = landmarks[8]
        dist = math.hypot(index_tip[0] - thumb_tip[0], index_tip[1] - thumb_tip[1])
        self.last_dist = dist

        # Map to 0.0-1.0
        vol = 0.0
        if dist > self.min_dist:
            vol = min(1.0, (dist - self.min_dist) / (self.max_dist - self.min_dist))
        
        self.__vol_buffer.append(vol)
        self.last_vol = sum(self.__vol_buffer) / len(self.__vol_buffer)

        # ── 2. Pinch Detection (Micro-adjustments) ──────────
        # Normalized Pinch detection (using distance relative to hand size if possible, 
        # but sticking to absolute for now per plan)
        is_pinch = dist < (config.PINCH_THRESHOLD * self.max_dist)
        pinch_delta = dist - self.last_pinch_dist
        self.last_pinch_dist = dist

        # ── 3. Swipe Detection (Velocity Based) ──────────────
        wrist = landmarks[0]
        self.swipe_buffer.append(wrist)
        
        detected_event = None
        if len(self.swipe_buffer) == config.SWIPE_WINDOW and self.swipe_cooldown_counter == 0:
            # dx normalized by frame width (assuming 640 mostly)
            dx = (self.swipe_buffer[-1][0] - self.swipe_buffer[0][0]) / 640.0
            velocity = dx / config.SWIPE_WINDOW
            
            if velocity > config.SWIPE_THRESHOLD:
                detected_event = "SWIPE_RIGHT"
                self.swipe_cooldown_counter = config.SWIPE_COOLDOWN
                self.swipe_buffer.clear()
            elif velocity < -config.SWIPE_THRESHOLD:
                detected_event = "SWIPE_LEFT"
                self.swipe_cooldown_counter = config.SWIPE_COOLDOWN
                self.swipe_buffer.clear()

        return self.last_vol, detected_event

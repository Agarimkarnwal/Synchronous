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

        # Pose state
        self.pose_cooldown_counter = 0

    def process(self, landmarks):
        """Processes landmarks to return current volume level and detected events."""
        if not landmarks:
            return self.last_vol, None

        # 1. Update Cooldowns
        if self.swipe_cooldown_counter > 0:
            self.swipe_cooldown_counter -= 1
        if self.pose_cooldown_counter > 0:
            self.pose_cooldown_counter -= 1

        # ── 1. Pose Detection (Detect fingers first) ────────
        # Standard: Tip < PIP means finger is "up" in mirrored view
        index_up = landmarks[8][1]  < landmarks[6][1]
        mid_up   = landmarks[12][1] < landmarks[10][1]
        ring_up  = landmarks[16][1] < landmarks[14][1]
        pinky_up = landmarks[20][1] < landmarks[18][1]
        thumb_up = landmarks[4][1]  < landmarks[2][1] # Simple orientation check
        
        up_count = sum([index_up, mid_up, ring_up, pinky_up])
        
        detected_event = None
        
        if self.pose_cooldown_counter == 0:
            # 1 Finger (Index) -> PLAY / PAUSE
            if index_up and not mid_up and not ring_up and not pinky_up:
                detected_event = "TOGGLE_PLAY"
                self.pose_cooldown_counter = 45 # ~1.5s lock
            
            # 3 Fingers (Index, Middle, Ring) -> MUTE / UNMUTE
            elif index_up and mid_up and ring_up and not pinky_up:
                detected_event = "TOGGLE_MUTE"
                self.pose_cooldown_counter = 45

        # ── 2. Volume Slider (2-Finger Distance: Thumb + Index) ──
        thumb_tip = landmarks[4]
        index_tip = landmarks[8]
        dist = math.hypot(index_tip[0] - thumb_tip[0], index_tip[1] - thumb_tip[1])
        self.last_dist = dist

        # Linear normalization
        raw_vol = 0.0
        if dist > self.min_dist:
            raw_vol = min(1.0, (dist - self.min_dist) / (self.max_dist - self.min_dist))
        
        # APPLY CUBIC SMOOTHING: vol = raw_vol^3
        # This gives MUCH more resolution at the lower end, fixing "all or nothing"
        smooth_vol = math.pow(raw_vol, 3)
        
        self.__vol_buffer.append(smooth_vol)
        self.last_vol = sum(self.__vol_buffer) / len(self.__vol_buffer)

        # ── 3. Swipe Detection (Velocity Based) ──────────────
        wrist = landmarks[0]
        self.swipe_buffer.append(wrist)
        
        # Final check for Swipes if no pose detected
        if not detected_event and len(self.swipe_buffer) == config.SWIPE_WINDOW and self.swipe_cooldown_counter == 0:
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

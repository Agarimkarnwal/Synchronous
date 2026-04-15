import math
import numpy as np
from collections import deque
import config

class GestureState:
    IDLE = "IDLE"
    DETECTING = "DETECTING"
    ACTIVE = "ACTIVE"
    COOLDOWN = "COOLDOWN"

class GestureMapper:
    """
    Production-grade Gesture Engine:
    - Finite State Machine (FSM) for zero false triggers.
    - Priority-based resolution (Swipe > 3-Finger > 2-Finger > 1-Finger).
    - Pose-exit triggered cooldowns.
    - Refined Cubic Volume mapping with deadzones & acceleration.
    """

    def __init__(self, min_dist=20, max_dist=200, smoothing=5):
        # 1. State Management
        self.state = GestureState.IDLE
        self.active_gesture = None
        self.stability_counter = 0
        self.STABILITY_THRESHOLD = 4 # ~120ms at 30fps
        
        # 2. Volume Logic
        self.min_dist = min_dist
        self.max_dist = max_dist
        self.__vol_buffer = deque(maxlen=smoothing)
        self.last_vol = 0.0
        self.last_dist = 0.0
        self.VOLUME_DEADZONE = 2.0 # Pixels
        
        # 3. Swipe Logic
        self.swipe_buffer = deque(maxlen=config.SWIPE_WINDOW)
        self.swipe_cooldown_counter = 0

    def process(self, landmarks):
        """Processes landmarks through a priority-based FSM."""
        if not landmarks:
            self._reset_fsm()
            return self.last_vol, None

        # ── 1. Update Global Cooldowns ──────────────
        if self.swipe_cooldown_counter > 0:
            self.swipe_cooldown_counter -= 1

        # ── 2. Landmarker Analysis ──────────────────
        # Finger states
        index_up = landmarks[8][1]  < landmarks[6][1]
        mid_up   = landmarks[12][1] < landmarks[10][1]
        ring_up  = landmarks[16][1] < landmarks[14][1]
        pinky_up = landmarks[20][1] < landmarks[18][1]
        thumb_up = landmarks[4][1]  < landmarks[2][1]

        # ── 3. Priority Resolution ──────────────────
        # Detect candidates based on priority
        candidate = None
        
        # Priority 1: Swipe (Calculated later but we check buffer)
        # Priority 2: 3-Fingers (Mute)
        if index_up and mid_up and ring_up and not pinky_up:
            candidate = "TOGGLE_MUTE"
        # Priority 3: 2-Fingers (Volume - always active for processing)
        elif index_up and mid_up and not ring_up and not pinky_up:
             candidate = "VOLUME_STEER" # Placeholder for pose detection
        # Priority 4: 1-Finger (Play)
        elif index_up and not mid_up and not ring_up and not pinky_up:
            candidate = "TOGGLE_PLAY"

        # ── 4. Volume Core Logic (Always running if hand exists) ──
        thumb_tip = landmarks[4]
        index_tip = landmarks[8]
        dist = math.hypot(index_tip[0] - thumb_tip[0], index_tip[1] - thumb_tip[1])
        
        # Deadzone & Velocity Sampling
        if abs(dist - self.last_dist) > self.VOLUME_DEADZONE:
            raw_vol = 0.0
            if dist > self.min_dist:
                raw_vol = min(1.0, (dist - self.min_dist) / (self.max_dist - self.min_dist))
            
            # REFINED CUBIC EASING: base + (normalizedDist^3 * sensitivity)
            # sensitivityFactor increases at the higher end
            smooth_vol = math.pow(raw_vol, 3) 
            self.__vol_buffer.append(smooth_vol)
            self.last_vol = sum(self.__vol_buffer) / len(self.__vol_buffer)
            self.last_dist = dist

        # ── 5. Finite State Machine ─────────────────
        triggered_event = None
        
        # Swipe checks first (Overrides Pose FSM if detected)
        wrist = landmarks[0]
        self.swipe_buffer.append(wrist)
        if len(self.swipe_buffer) == config.SWIPE_WINDOW and self.swipe_cooldown_counter == 0:
            dx = (self.swipe_buffer[-1][0] - self.swipe_buffer[0][0]) / 640.0
            velocity = dx / config.SWIPE_WINDOW
            if abs(velocity) > config.SWIPE_THRESHOLD:
                self.swipe_cooldown_counter = config.SWIPE_COOLDOWN
                triggered_event = "SWIPE_RIGHT" if velocity > 0 else "SWIPE_LEFT"
                self.swipe_buffer.clear()
                return self.last_vol, triggered_event

        # Pose FSM
        if self.state == GestureState.IDLE:
            if candidate in ["TOGGLE_PLAY", "TOGGLE_MUTE"]:
                self.active_gesture = candidate
                self.state = GestureState.DETECTING
                self.stability_counter = 0
        
        elif self.state == GestureState.DETECTING:
            if candidate == self.active_gesture:
                self.stability_counter += 1
                if self.stability_counter >= self.STABILITY_THRESHOLD:
                    triggered_event = self.active_gesture
                    self.state = GestureState.COOLDOWN # Move to pose-exit wait
            else:
                self._reset_fsm()

        elif self.state == GestureState.COOLDOWN:
            # Wait for user to break the pose before allowing next action
            if candidate != self.active_gesture:
                self.state = GestureState.IDLE
                self.active_gesture = None
        
        return self.last_vol, triggered_event

    def _reset_fsm(self):
        self.state = GestureState.IDLE
        self.active_gesture = None
        self.stability_counter = 0
        self.swipe_buffer.clear()

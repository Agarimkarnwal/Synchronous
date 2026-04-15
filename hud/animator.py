import time
import numpy as np
import config

def ease_out_cubic(t):
    return 1 - pow(1 - t, 3)

class GestureAnimator:
    """
    Manages the lifecycle of gesture popups using a 4-state machine.
    States: IDLE -> SCALE_IN -> HOLD -> FADE_OUT -> IDLE
    """
    IDLE     = 0
    SCALE_IN = 1
    HOLD     = 2
    FADE_OUT = 3

    def __init__(self):
        self.state = self.IDLE
        self.gesture_name = ""
        self.app_name = ""
        self.frame_count = 0
        
        # Current derived visual properties
        self.alpha = 0.0
        self.scale = 1.0

    def trigger(self, gesture_name, app_name=""):
        """Resets the state machine to start a new animation sequence."""
        self.gesture_name = gesture_name
        self.app_name = app_name
        self.state = self.SCALE_IN
        self.frame_count = 0
        self.alpha = 1.0
        self.scale = config.POPUP_SCALE_START

    def tick(self):
        """Advances the animation by one frame and updates alpha/scale."""
        if self.state == self.IDLE:
            return

        self.frame_count += 1

        if self.state == self.SCALE_IN:
            progress = self.frame_count / config.POPUP_FRAMES_IN
            eased = ease_out_cubic(progress)
            self.scale = config.POPUP_SCALE_START + eased * (1.0 - config.POPUP_SCALE_START)
            self.alpha = 1.0
            
            if self.frame_count >= config.POPUP_FRAMES_IN:
                self.state = self.HOLD
                self.frame_count = 0

        elif self.state == self.HOLD:
            self.scale = 1.0
            self.alpha = 1.0
            if self.frame_count >= config.POPUP_FRAMES_HOLD:
                self.state = self.FADE_OUT
                self.frame_count = 0

        elif self.state == self.FADE_OUT:
            progress = self.frame_count / config.POPUP_FRAMES_OUT
            self.alpha = 1.0 - progress
            self.scale = 1.0
            
            if self.frame_count >= config.POPUP_FRAMES_OUT:
                self.state = self.IDLE
                self.frame_count = 0
                self.alpha = 0.0

    @property
    def is_active(self):
        return self.state != self.IDLE

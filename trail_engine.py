from collections import deque
import cv2
import numpy as np
import config

class TrailEngine:
    """
    Manages motion trails for specific hand landmarks.
    Tracks wrist (0) and finger tips (4, 8) only to maintain top-tier performance.
    """
    
    def __init__(self):
        self.trails = {lm_id: deque(maxlen=config.TRAIL_LENGTH) for lm_id in config.TRAIL_LANDMARKS}

    def update(self, landmarks):
        """Pushes new positions to each tracked landmark's deque."""
        if not landmarks:
            # Clear trails if no hand is detected to avoid stale visual artifacts
            for d in self.trails.values():
                d.clear()
            return

        for lm_id in config.TRAIL_LANDMARKS:
            if lm_id < len(landmarks):
                self.trails[lm_id].append(landmarks[lm_id])

    def draw(self, frame):
        """
        Iterates through deques from oldest to newest.
        Applies decaying alpha and increasing radius to create a 'bullet-time' effect.
        """
        overlay = frame.copy()
        
        for lm_id, points in self.trails.items():
            pts_list = list(points)
            num_pts = len(pts_list)
            
            for i, pt in enumerate(pts_list):
                # Calculate progress (0.0 at oldest, 1.0 at newest)
                progress = i / config.TRAIL_LENGTH
                
                # Decay alpha: oldest is most transparent
                alpha = config.TRAIL_ALPHA_START * (config.TRAIL_ALPHA_DECAY ** (num_pts - 1 - i))
                
                # Radius grows as it gets newer
                radius = int(np.interp(i, [0, config.TRAIL_LENGTH], [1, 4]))
                
                # Color lerp: PURPLE (old) → CYAN (new)
                color = tuple(int(config.PURPLE[j] + progress * (config.CYAN[j] - config.PURPLE[j])) for j in range(3))
                
                cv2.circle(overlay, pt, radius, color, thickness=-1, lineType=cv2.LINE_AA)
                
                # Blend this specific point's glow onto the frame
                # Optimization: We could blend once at the end, but per-point alpha 
                # allows for the 'fading' trail effect.
                cv2.addWeighted(overlay, alpha, frame, 1 - alpha, 0, frame)
                
                # Reset overlay for next point or keep it? 
                # To avoid accumulation, we should either blend at the end or reset.
                # Resetting is safer for correct transparency.
                overlay = frame.copy()

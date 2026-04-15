import cv2
import numpy as np

class HUDRenderer:
    """Renders all overlays onto the OpenCV frame."""

    # Class-level constants
    COLOR_BAR_BG = (50, 50, 50)
    COLOR_TEXT = (255, 255, 255)
    COLOR_LINE = (255, 0, 0)
    COLOR_CIRCLE = (0, 0, 255)
    FONT = cv2.FONT_HERSHEY_SIMPLEX

    def __init__(self, frame_w: int, frame_h: int):
        self.frame_w = frame_w
        self.frame_h = frame_h

    def draw_volume_bar(self, frame: np.ndarray, volume: float) -> np.ndarray:
        """Draws a vertical volume bar on the right side."""
        # Volume bar coordinates
        bar_x = self.frame_w - 50
        bar_y_bottom = self.frame_h - 50
        bar_y_top = 50
        bar_w = 20

        # Draw background bar
        cv2.rectangle(frame, (bar_x, bar_y_top), (bar_x + bar_w, bar_y_bottom), self.COLOR_BAR_BG, cv2.FILLED)

        # Color calculation based on volume level
        if volume > 0.7:
            color = (0, 0, 255) # Red
        elif volume > 0.3:
            color = (0, 255, 255) # Yellow
        else:
            color = (0, 255, 0) # Green

        # Draw filled bar based on volume (volume is 0.0-1.0)
        fill_y = int(bar_y_bottom - volume * (bar_y_bottom - bar_y_top))
        cv2.rectangle(frame, (bar_x, fill_y), (bar_x + bar_w, bar_y_bottom), color, cv2.FILLED)

        # Draw percentage text
        vol_pct = int(volume * 100)
        cv2.putText(frame, f'{vol_pct}%', (bar_x - 10, bar_y_bottom + 30), self.FONT, 0.7, self.COLOR_TEXT, 2)

        return frame

    def draw_finger_line(self, frame: np.ndarray, p1: tuple[int, int], p2: tuple[int, int], distance: float) -> np.ndarray:
        """Draws line and points between thumb and index, and distance."""
        # Line between thumb and index
        cv2.line(frame, p1, p2, self.COLOR_LINE, 3)
        # Circle at fingertips
        cv2.circle(frame, p1, 8, self.COLOR_CIRCLE, cv2.FILLED)
        cv2.circle(frame, p2, 8, self.COLOR_CIRCLE, cv2.FILLED)

        # Distance at midpoint
        cx, cy = (p1[0] + p2[0]) // 2, (p1[1] + p2[1]) // 2
        cv2.putText(frame, f'{int(distance)}px', (cx - 20, cy - 20), self.FONT, 0.5, self.COLOR_TEXT, 1)

        return frame

    def draw_fps(self, frame: np.ndarray, fps: float) -> np.ndarray:
        """Draws the current FPS on the frame."""
        cv2.putText(frame, f'FPS: {int(fps)}', (20, 50), self.FONT, 1, self.COLOR_TEXT, 2)
        return frame

    def draw_gesture_label(self, frame: np.ndarray, label: str) -> np.ndarray:
        """Shows current gesture name top-left."""
        cv2.putText(frame, label, (20, 90), self.FONT, 1, (255, 200, 0), 2)
        return frame

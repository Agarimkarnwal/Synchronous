import math
from collections import deque

class GestureVolumeMapper:
    """Core logic: maps thumb-index distance to volume level with smoothing."""

    def __init__(self, min_dist: int = 20, max_dist: int = 200, smoothing: int = 5):
        """Initializes the mapper with distance ranges and smoothing window."""
        self.min_dist = min_dist
        self.max_dist = max_dist
        self.smoothing = smoothing
        self.__buffer = deque(maxlen=smoothing)
        self.__last_dist = 0.0
        self.__last_vol = 0.0

    def compute(self, landmarks: list[tuple[int, int]]) -> float:
        """
        Extracts thumb (4) and index (8), calculates normalized distance,
        applies rolling average, and returns smoothed volume (0.0-1.0).
        """
        if not landmarks or len(landmarks) < 9:
            return self.__last_vol

        x1, y1 = landmarks[4]
        x2, y2 = landmarks[8]

        # Euclidean distance
        dist = math.hypot(x2 - x1, y2 - y1)
        self.__last_dist = float(dist)

        # Normalize distance to 0.0-1.0 scale
        if dist < self.min_dist:
            vol = 0.0
        elif dist > self.max_dist:
            vol = 1.0
        else:
            vol = (dist - self.min_dist) / (self.max_dist - self.min_dist)

        # Apply rolling average
        self.__buffer.append(vol)
        smoothed_vol = sum(self.__buffer) / len(self.__buffer)
        
        self.__last_vol = float(smoothed_vol)
        return self.__last_vol

    @property
    def last_distance(self) -> float:
        """Returns the raw pixel distance from the last computation."""
        return self.__last_dist

    @property
    def last_volume(self) -> float:
        """Returns the smoothed volume from the last computation."""
        return self.__last_vol

import os
import sys
import numpy as np

class VolumeController:
    """Wraps system volume API to get and set system volume (0.0–1.0)."""

    def __init__(self):
        """Auto-detects OS and connects to audio endpoint."""
        self.__min_vol: float = 0.0
        self.__max_vol: float = 1.0
        self.__volume_interface = None

        if sys.platform == 'win32':
            try:
                from pycaw.pycaw import AudioUtilities
                device = AudioUtilities.GetSpeakers()
                # Modern pycaw: EndpointVolume is a property on the AudioDevice object
                self.__volume_interface = device.EndpointVolume
                vol_range = self.__volume_interface.GetVolumeRange()
                self.__min_vol = float(vol_range[0])  # dB min (e.g. -65.25)
                self.__max_vol = float(vol_range[1])  # dB max (e.g.   0.0)
            except Exception as e:
                print(f"[VolumeController] pycaw init failed: {e}")
                print("[VolumeController] Volume control disabled — check pycaw installation.")
        elif sys.platform == 'darwin':
            print("[VolumeController] macOS detected — using osascript fallback.")
        elif sys.platform.startswith('linux'):
            print("[VolumeController] Linux detected — using pactl fallback.")

    def set_volume(self, level: float) -> None:
        """Sets system volume. level is 0.0–1.0, clamped internally."""
        level = max(0.0, min(1.0, float(level)))
        if sys.platform == 'win32' and self.__volume_interface is not None:
            vol_db = float(np.interp(level, [0.0, 1.0], [self.__min_vol, self.__max_vol]))
            self.__volume_interface.SetMasterVolumeLevel(vol_db, None)
        elif sys.platform == 'darwin':
            os.system(f"osascript -e 'set volume output volume {int(level * 100)}'")
        elif sys.platform.startswith('linux'):
            os.system(f"pactl set-sink-volume @DEFAULT_SINK@ {int(level * 100)}%")

    def get_volume(self) -> float:
        """Returns current system volume as 0.0–1.0."""
        if sys.platform == 'win32' and self.__volume_interface is not None:
            vol_db = self.__volume_interface.GetMasterVolumeLevel()
            return float(np.interp(vol_db, [self.__min_vol, self.__max_vol], [0.0, 1.0]))
        return 0.5  # neutral fallback for non-Windows

    @property
    def volume(self) -> float:
        """Current volume (0.0–1.0), updated on every access."""
        return self.get_volume()

import sys
import logging

logger = logging.getLogger(__name__)

class WindowManager:
    """Handles cross-platform window detection and focus."""
    
    def __init__(self):
        self.platform = sys.platform
        if self.platform == 'win32':
            import pygetwindow as gw
            self.gw = gw

    def get_window(self, window_name: str):
        """Finds a matching window by partial title without focusing it."""
        if self.platform == 'win32':
            windows = self.gw.getWindowsWithTitle(window_name)
            for win in windows:
                if win.visible and win.width > 0:
                    return win
        return None

    def focus_window(self, window_name: str) -> bool:
        """Finds a matching window by partial title and brings it to the foreground."""
        win = self.get_window(window_name)
        if win:
            try:
                if win.isMinimized:
                    win.restore()
                win.activate()
                return True
            except Exception as e:
                logger.error(f"Failed to activate window {window_name}: {e}")
        return False

    def find_active_media_app(self) -> str:
        """Checks for known media applications without stealing focus."""
        targets = [("Spotify", "Spotify"), ("YouTube", "YouTube"), ("Chrome", "Google Chrome")]
        for app_name, partial_title in targets:
            if self.get_window(partial_title):
                return app_name
        return ""

    def focus_media_application(self) -> str:
        """
        Tries to focus a known media application (Spotify, Chrome tabs with YouTube).
        Returns the name of the matched application, or an empty string.
        """
        targets = [
            ("Spotify", "Spotify"),
            ("YouTube", "YouTube"),
            ("Chrome", "Google Chrome"),
            ("Firefox", "Mozilla Firefox"),
            ("Edge", "Edge")
        ]
        
        for app_name, partial_title in targets:
            if self.focus_window(partial_title):
                logger.info(f"Focused {app_name} successfully.")
                return app_name
                
        logger.warning("No media window found to focus.")
        return ""

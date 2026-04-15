from PyQt6.QtCore import QObject, pyqtSignal, pyqtSlot

class NebulaBridge(QObject):
    """
    The Javascript-Python communications bridge.
    Exposed to the web frontend via QWebChannel as 'backend'.
    """
    
    # Signals emitted from Python, caught by Javascript
    stats_emitted = pyqtSignal(dict)
    gesture_emitted = pyqtSignal(str, str)
    frame_ready = pyqtSignal(str) # Base64 encoded image
    
    def __init__(self):
        super().__init__()

    @pyqtSlot(int)
    def set_app_volume(self, value):
        """Allow JS to set volume if user interacts with web sliders."""
        # This will be linked to the volume_controller later if needed
        print(f"Bridge: Volume set requested via UI: {value}")

    @pyqtSlot(str)
    def trigger_log(self, message):
        """Allow JS to log back to Python console."""
        print(f"Nebula UI Log: {message}")

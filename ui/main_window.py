import os
from PyQt6.QtWidgets import QMainWindow
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtWebChannel import QWebChannel
from PyQt6.QtCore import QUrl
from bridge import NebulaBridge

class GestureControlPro(QMainWindow):
    """
    Kinetic Pro v2.0 Main Window.
    Uses QWebEngineView to render the Nebula design system.
    """
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Kinetic Pro v2.0 | Nebula")
        self.resize(1280, 800)
        
        # 1. Setup WebEngine View
        self.web_view = QWebEngineView()
        self.setCentralWidget(self.web_view)
        
        # 2. Setup Bridge Channel
        self.channel = QWebChannel()
        self.bridge = NebulaBridge()
        self.channel.registerObject("backend", self.bridge)
        self.web_view.page().setWebChannel(self.channel)
        
        # 3. Load the Dashboard
        html_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "web", "index.html"))
        self.web_view.load(QUrl.fromLocalFile(html_path))
        
        # Enable developer tools for debugging if needed (remove in final)
        # self.web_view.page().setInspectedPage(self.web_view.page())

    def update_ui_from_worker(self, data):
        """Pipes raw data from the GestureWorker into the Bridge for the Web UI."""
        self.bridge.stats_emitted.emit(data)
        
    def trigger_gesture_feedback(self, gesture_name, app_name):
        """Explicitly triggers the 'toast' feedback in the Web UI."""
        self.bridge.gesture_emitted.emit(gesture_name, app_name)
        
    def update_camera_frame(self, base64_image):
        """Passes the processed frame to the web canvas."""
        self.bridge.frame_ready.emit(base64_image)

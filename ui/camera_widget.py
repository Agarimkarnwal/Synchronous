import cv2
from PyQt6.QtWidgets import QLabel, QSizePolicy
from PyQt6.QtGui import QImage, QPixmap
from PyQt6.QtCore import Qt, pyqtSlot

class CameraWidget(QLabel):
    """
    Highly optimized widget for displaying the OpenCV video feed.
    Features:
    - Maintains aspect ratio
    - Efficient QImage conversion
    - Responsive resizing
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setMinimumSize(640, 480)
        self.setObjectName("CameraWidget")
        
        # Placeholder text while camera loads
        self.setText("INITIALIZING SECURE CAM FEED...")
        self.setStyleSheet("color: rgba(255, 255, 255, 0.3); font-family: 'JetBrains Mono';")

    @pyqtSlot(object)
    def update_frame(self, frame):
        """Standard slot to receive OpenCV BGR frames and render them."""
        # Convert BGR to RGB
        rgb_image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        h, w, ch = rgb_image.shape
        bytes_per_line = ch * w
        
        # Create QImage and scale it nicely
        qt_image = QImage(rgb_image.data, w, h, bytes_per_line, QImage.Format.Format_RGB888)
        pixmap = QPixmap.fromImage(qt_image)
        
        # Smoothly scale to fill widget while maintaining aspect ratio
        scaled_pixmap = pixmap.scaled(self.size(), Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
        self.setPixmap(scaled_pixmap)

from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QScrollArea, QFrame
from PyQt6.QtCore import Qt
from ui.glass_card import GlassCard
import styles
import config

class StatsPanel(QWidget):
    """
    Right Sidebar Stats Panel (300px) following the design system:
    - Live Metrics (FPS, Latency, CPU, Memory)
    - Now Playing (Dynamic metadata)
    - Active Gesture status
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("StatsPanel")
        self.setStyleSheet(styles.STATS_PANEL_STYLE)
        
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(20, 20, 20, 20)
        self.layout.setSpacing(20)
        
        # 1. Header
        self.header = QLabel("LIVE METRICS")
        self.header.setStyleSheet(f"color: {styles.bgr_to_hex(config.PRIMARY)}; font-size: 12px; font-weight: bold; letter-spacing: 1.5px;")
        self.layout.addWidget(self.header)
        
        # 2. Metric Cards
        self.fps_card = GlassCard("FPS", "60")
        self.lat_card = GlassCard("Latency", "4ms")
        self.cpu_card = GlassCard("CPU Usage", "12%")
        self.mem_card = GlassCard("Memory", "145MB")
        
        self.layout.addWidget(self.fps_card)
        self.layout.addWidget(self.lat_card)
        self.layout.addWidget(self.cpu_card)
        self.layout.addWidget(self.mem_card)

        # 3. Now Playing Section
        self.layout.addSpacing(20)
        self.np_header = QLabel("NOW PLAYING")
        self.np_header.setStyleSheet(f"color: {styles.bgr_to_hex(config.PRIMARY)}; font-size: 12px; font-weight: bold; letter-spacing: 1.5px;")
        self.layout.addWidget(self.np_header)
        
        self.np_card = GlassCard("Spotify", "Blinding Lights")
        self.layout.addWidget(self.np_card)
        
        # 4. Gesture History / Status
        self.layout.addSpacing(20)
        self.gst_header = QLabel("GESTURE ENGINE")
        self.gst_header.setStyleSheet(f"color: {styles.bgr_to_hex(config.PRIMARY)}; font-size: 12px; font-weight: bold; letter-spacing: 1.5px;")
        self.layout.addWidget(self.gst_header)
        
        self.gst_card = GlassCard("Current Gesture", "NONE")
        self.layout.addWidget(self.gst_card)
        
        self.layout.addStretch()

    def update_metrics(self, fps, latency, cpu, memory=150):
        self.fps_card.update_value(f"{int(fps)}")
        self.lat_card.update_value(f"{int(latency)}ms")
        self.cpu_card.update_value(f"{int(cpu)}%")
        self.mem_card.update_value(f"{int(memory)}MB")

    def update_gesture(self, gesture_name):
        self.gst_card.update_value(gesture_name.upper())

    def update_media(self, app, title):
        self.np_card.title_label.setText(app)
        self.np_card.update_value(title)

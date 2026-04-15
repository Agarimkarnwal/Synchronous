from PyQt6.QtWidgets import QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QFrame, QStackedWidget, QLabel
from PyQt6.QtCore import Qt, QSize
import styles
import config
from ui.navigation import Sidebar
from ui.stats_panel import StatsPanel

class GestureControlPro(QMainWindow):
    """
    Main Application Window:
    - Left Sidebar (Navigation)
    - Center (Stacked Dashboard Pages)
    - Right Sidebar (Live Metrics)
    """
    def __init__(self):
        super().__init__()
        self.setWindowTitle("GestureControl Pro")
        self.resize(1280, 800)
        self.setStyleSheet(styles.MAIN_WINDOW_STYLE)
        
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        
        self.main_layout = QHBoxLayout(self.central_widget)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)
        
        # 1. Left Sidebar
        self.sidebar = Sidebar(self)
        self.sidebar.nav_requested.connect(self._on_navigation_requested)
        self.main_layout.addWidget(self.sidebar)
        
        # 2. Center Content Area (Stacked)
        self.pages = QStackedWidget()
        
        # -- PAGE 0: DASHBOARD (Video Feed)
        self.dashboard_page = QWidget()
        self.dash_layout = QVBoxLayout(self.dashboard_page)
        self.dash_layout.setContentsMargins(40, 40, 40, 40)
        self.video_container = QFrame()
        self.video_container.setObjectName("GlassCard")
        self.video_container.setStyleSheet(styles.GLASS_CARD_STYLE)
        self.video_layout = QVBoxLayout(self.video_container)
        self.dash_layout.addWidget(self.video_container)
        self.pages.addWidget(self.dashboard_page)
        
        # -- PAGE 4: SETTINGS
        self.settings_page = QWidget()
        self.settings_layout = QVBoxLayout(self.settings_page)
        self.settings_layout.setContentsMargins(40, 40, 40, 40)
        self.settings_card = QFrame()
        self.settings_card.setObjectName("GlassCard")
        self.settings_card.setStyleSheet(styles.GLASS_CARD_STYLE)
        self.sc_layout = QVBoxLayout(self.settings_card)
        
        title = QLabel("SETTINGS")
        title.setObjectName("CardTitle")
        self.sc_layout.addWidget(title)
        self.sc_layout.addWidget(QLabel("Gesture Sensitivity: HIGH"))
        self.sc_layout.addStretch()
        
        self.settings_layout.addWidget(self.settings_card)
        self.pages.addWidget(self.settings_page)
        
        self.main_layout.addWidget(self.pages)
        
        # 3. Right Sidebar
        self.stats_panel = StatsPanel(self)
        self.main_layout.addWidget(self.stats_panel)

    def _on_navigation_requested(self, index):
        """Switches the visible page. Index 4 is Settings in the sidebar list."""
        # For now, map sidebar indices to stacked widget indices
        # Sidebar: 0=Dashboard, 1=Volume, 2=Media, 3=Library, 4=Settings
        if index == 0:
            self.pages.setCurrentIndex(0)
        elif index == 4:
            self.pages.setCurrentIndex(1)
        else:
            # Fallback or placeholder for other pages
            pass

    def update_ui_from_worker(self, data):
        if 'fps' in data:
            self.stats_panel.update_metrics(data['fps'], data['lat'], data['cpu'])
        if 'gesture' in data:
            self.stats_panel.update_gesture(data['gesture'])
        if 'app' in data:
            self.stats_panel.update_media(data['app'], data['title'])

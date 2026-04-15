from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton, QSpacerItem, QSizePolicy
from PyQt6.QtCore import Qt, pyqtSignal
import config
import styles

class Sidebar(QWidget):
    """
    Left Navigation Sidebar (240px).
    Emits nav_requested(int) signal when a page button is clicked.
    """
    nav_requested = pyqtSignal(int)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("Sidebar")
        self.setStyleSheet(styles.SIDEBAR_STYLE)
        
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 20, 0, 20)
        self.layout.setSpacing(0)
        
        # 1. Logo Section
        self.logo_label = QLabel("GestureControl Pro")
        self.logo_label.setObjectName("SidebarLogo")
        self.layout.addWidget(self.logo_label)
        
        self.layout.addSpacing(20)
        
        # 2. Navigation Items
        self.nav_items = [
            ("Dashboard", "🎮"),
            ("Volume Control", "🔊"),
            ("Media Player", "▶️"),
            ("Gesture Library", "📚"),
            ("Settings", "⚙️"),
            ("Logs & Debug", "📝"),
            ("Help & Docs", "ℹ️")
        ]
        
        self.buttons = []
        for i, (text, icon) in enumerate(self.nav_items):
            btn = QPushButton(f"{icon}  {text}")
            btn.setObjectName("NavButton")
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            
            # Custom property for active state styling
            btn.setProperty("active", False)
            btn.clicked.connect(lambda checked, idx=i: self._on_button_clicked(idx))
            
            self.layout.addWidget(btn)
            self.buttons.append(btn)
        
        # Set first button as active by default
        self.set_active_button(0)
        
        # 3. Bottom Spacer
        self.layout.addStretch()
        
        # 4. Version Info
        self.version_label = QLabel("v2.0.1")
        self.version_label.setStyleSheet(f"color: {styles.bgr_to_hex(config.TEXT_MUTED)}; padding: 20px; font-size: 11px;")
        self.layout.addWidget(self.version_label)

    def _on_button_clicked(self, index):
        self.set_active_button(index)
        self.nav_requested.emit(index)

    def set_active_button(self, index):
        """Updates the visual active state of the navigation buttons."""
        for i, btn in enumerate(self.buttons):
            is_active = (i == index)
            btn.setProperty("active", is_active)
            btn.style().unpolish(btn)
            btn.style().polish(btn)

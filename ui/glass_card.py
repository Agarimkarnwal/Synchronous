from PyQt6.QtWidgets import QFrame, QVBoxLayout, QLabel
from PyQt6.QtCore import Qt
import styles

class GlassCard(QFrame):
    """
    Base Glassmorphic Card component following the user's design system:
    - Background: rgba(255, 255, 255, 0.08)
    - Backdrop Filter: blur(10px) (Simulated via QSS & Layering)
    - Border: 1px solid rgba(255, 255, 255, 0.2)
    - Border-Radius: 16px
    """
    def __init__(self, title, value="", parent=None):
        super().__init__(parent)
        self.setObjectName("GlassCard")
        self.setStyleSheet(styles.GLASS_CARD_STYLE)
        
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(20, 20, 20, 20)
        self.layout.setSpacing(8)
        
        self.title_label = QLabel(title)
        self.title_label.setObjectName("CardTitle")
        
        self.value_label = QLabel(str(value))
        self.value_label.setObjectName("CardValue")
        
        self.layout.addWidget(self.title_label)
        self.layout.addWidget(self.value_label)
        self.layout.addStretch()

    def update_value(self, new_value):
        """Standard method to update the metrics displayed in the card."""
        self.value_label.setText(str(new_value))

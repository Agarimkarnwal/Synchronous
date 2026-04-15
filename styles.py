import config

# Helper to convert BGR color to RGBA string for CSS
def bgr_to_rgba(bgr, alpha=1.0):
    return f"rgba({bgr[2]}, {bgr[1]}, {bgr[0]}, {alpha})"

def bgr_to_hex(bgr):
    return "#{:02x}{:02x}{:02x}".format(bgr[2], bgr[1], bgr[0])

# ── GLOBAL DASHBOARD STYLE ───────────────────────────
MAIN_WINDOW_STYLE = f"""
    QMainWindow {{
        background-color: {bgr_to_hex(config.NEUTRAL_BG)};
    }}
"""

# ── SIDEBAR STYLE ────────────────────────────────────
SIDEBAR_STYLE = f"""
    QWidget#Sidebar {{
        background-color: {bgr_to_rgba(config.NEUTRAL_BG, 0.95)};
        border-right: 1px solid {bgr_to_rgba(config.WHITE, 0.1)};
        min-width: 240px;
        max-width: 240px;
    }}
    
    QLabel#SidebarLogo {{
        font-size: 20px;
        font-weight: bold;
        color: {bgr_to_hex(config.PRIMARY)};
        padding: 20px;
    }}
    
    QPushButton#NavButton {{
        background-color: transparent;
        color: {bgr_to_hex(config.TEXT_MUTED)};
        border: none;
        border-radius: 8px;
        padding: 10px 16px;
        text-align: left;
        font-size: 14px;
        margin: 4px 12px;
    }}
    
    QPushButton#NavButton:hover {{
        background-color: {bgr_to_rgba(config.WHITE, 0.05)};
        color: {bgr_to_hex(config.TEXT_MAIN)};
    }}
    
    QPushButton#NavButton[active="true"] {{
        background-color: {bgr_to_rgba(config.PRIMARY, 0.1)};
        color: {bgr_to_hex(config.PRIMARY)};
        border-left: 4px solid {bgr_to_hex(config.PRIMARY)};
    }}
"""

# ── GLASS CARD STYLE ────────────────────────────────
GLASS_CARD_STYLE = f"""
    QFrame#GlassCard {{
        background-color: {bgr_to_rgba(config.WHITE, 0.08)};
        border: 1px solid {bgr_to_rgba(config.WHITE, 0.2)};
        border-radius: 16px;
    }}
    
    QLabel#CardTitle {{
        color: {bgr_to_hex(config.TEXT_MUTED)};
        font-size: 12px;
        font-weight: bold;
        text-transform: uppercase;
    }}
    
    QLabel#CardValue {{
        color: {bgr_to_hex(config.TEXT_MAIN)};
        font-size: 24px;
        font-weight: bold;
    }}
"""

# ── STATS PANEL STYLE ───────────────────────────────
STATS_PANEL_STYLE = f"""
    QWidget#StatsPanel {{
        background-color: {bgr_to_rgba(config.NEUTRAL_BG, 0.95)};
        border-left: 1px solid {bgr_to_rgba(config.WHITE, 0.1)};
        min-width: 300px;
        max-width: 300px;
    }}
"""

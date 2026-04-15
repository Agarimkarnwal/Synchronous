import cv2
import numpy as np
import config

def draw_glow_circle(frame, center, radius, color, layers=config.GLOW_LAYERS):
    """
    Renders a neon glow by drawing N concentric circles,
    each with decaying alpha and increasing thickness.
    """
    overlay = frame.copy()
    for i in range(layers):
        thickness = config.GLOW_THICKNESS_START - (i * 2)
        if thickness <= 0: thickness = 1
        
        alpha = config.GLOW_ALPHA_START * (config.GLOW_ALPHA_DECAY ** i)
        
        cv2.circle(overlay, center, radius, color, thickness=thickness, lineType=cv2.LINE_AA)
        cv2.addWeighted(overlay, alpha, frame, 1 - alpha, 0, frame)

def draw_glow_line(frame, pt1, pt2, color, layers=config.GLOW_LAYERS):
    """
    Same decay model as draw_glow_circle but for line segments.
    Used for skeleton rendering.
    """
    overlay = frame.copy()
    for i in range(layers):
        thickness = config.GLOW_THICKNESS_START - (i * 2)
        if thickness <= 0: thickness = 1
        
        alpha = config.GLOW_ALPHA_START * (config.GLOW_ALPHA_DECAY ** i)
        
        cv2.line(overlay, pt1, pt2, color, thickness=thickness, lineType=cv2.LINE_AA)
        cv2.addWeighted(overlay, alpha, frame, 1 - alpha, 0, frame)

def draw_glass_panel(frame, x, y, w, h, tint_color=config.DARK):
    """
    Exact Steps:
    1. roi = frame[y:y+h, x:x+w]
    2. blurred = cv2.GaussianBlur(roi, GLASS_BLUR_KERNEL, 0)
    3. tinted = cv2.addWeighted(blurred, 0.85, tint_overlay, 0.15, 0)
    4. frame[y:y+h, x:x+w] = tinted
    5. Draw border: draw_glow_line on all 4 edges with CYAN
    """
    # Performance check: ensure coordinates are within frame
    fh, fw = frame.shape[:2]
    x, y = max(0, x), max(0, y)
    w = min(w, fw - x)
    h = min(h, fh - y)
    
    if w <= 0 or h <= 0: return

    roi = frame[y:y+h, x:x+w]
    
    # 1. Blur
    blurred = cv2.GaussianBlur(roi, config.GLASS_BLUR_KERNEL, 0)
    
    # 2. Tint
    tint_overlay = np.full(blurred.shape, tint_color, dtype=np.uint8)
    tinted = cv2.addWeighted(blurred, 0.85, tint_overlay, config.GLASS_ALPHA, 0)
    
    # 3. Apply back to frame
    frame[y:y+h, x:x+w] = tinted
    
    # 4. Neon Border
    p1 = (x, y)
    p2 = (x + w, y)
    p3 = (x + w, y + h)
    p4 = (x, y + h)
    
    # Draw top, right, bottom, left glowing borders
    draw_glow_line(frame, p1, p2, config.CYAN, layers=2)
    draw_glow_line(frame, p2, p3, config.CYAN, layers=2)
    draw_glow_line(frame, p3, p4, config.CYAN, layers=2)
    draw_glow_line(frame, p4, p1, config.CYAN, layers=2)

def draw_radial_gauge(frame, center, volume_pct, color):
    """
    Renders: 3 concentric rings
    """
    cx, cy = center
    start_angle = config.GAUGE_START_ANGLE
    sweep = config.GAUGE_SWEEP
    radius = config.GAUGE_RADIUS
    thickness = config.GAUGE_THICKNESS

    # Ring 1: Static background track (Dark Gray)
    cv2.ellipse(frame, center, (radius, radius), 0, start_angle, start_angle + sweep, 
                config.GRAY, thickness, cv2.LINE_AA)

    # Ring 2: Active fill
    end_angle = start_angle + (volume_pct * sweep)
    
    # Color transition logic from plan:
    # 0-40% -> CYAN, 40-75% -> lerp(CYAN -> ORANGE), 75-100% -> lerp(ORANGE -> PINK)
    current_color = color # fallback
    if volume_pct <= 0.4:
        current_color = config.CYAN
    elif volume_pct <= 0.75:
        # lerp CYAN to ORANGE
        t = (volume_pct - 0.4) / (0.75 - 0.4)
        current_color = tuple(int(config.CYAN[j] + t * (config.ORANGE[j] - config.CYAN[j])) for j in range(3))
    else:
        # lerp ORANGE to PINK
        t = (volume_pct - 0.75) / (1.0 - 0.75)
        current_color = tuple(int(config.ORANGE[j] + t * (config.PINK[j] - config.ORANGE[j])) for j in range(3))

    cv2.ellipse(frame, center, (radius, radius), 0, start_angle, end_angle, 
                current_color, thickness, cv2.LINE_AA)
    
    # Add a little glow to the active tip
    tip_angle_rad = np.deg2rad(end_angle)
    tip_x = int(cx + radius * np.cos(tip_angle_rad))
    tip_y = int(cy + radius * np.sin(tip_angle_rad))
    draw_glow_circle(frame, (tip_x, tip_y), 5, current_color, layers=3)

    # Center text
    txt = f"{int(volume_pct * 100)}%"
    cv2.putText(frame, txt, (cx - 25, cy + 10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, config.CYAN, 2, cv2.LINE_AA)

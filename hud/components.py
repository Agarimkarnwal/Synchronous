import cv2
import config
from hud.primitives import draw_glass_panel, draw_radial_gauge, draw_glow_line, draw_glow_circle

def draw_volume_panel(frame, volume_pct, is_locked):
    """
    Composes:
    1. draw_glass_panel()   @ position (20, 20, 214, 214)
    2. draw_radial_gauge()  @ center (107, 107) local -> (127, 127) global
    3. Lock icon (padlock shape in cv2 primitives) if is_locked=True
    4. Label "VOLUME" below gauge in CYAN
    """
    x, y, w, h = 20, 20, 214, 214
    draw_glass_panel(frame, x, y, w, h)
    
    center_global = (x + 107, y + 107)
    draw_radial_gauge(frame, center_global, volume_pct, config.CYAN)
    
    if is_locked:
        # Draw a simple padlock shape
        lock_x, lock_y = x + w - 30, y + 30
        cv2.rectangle(frame, (lock_x - 5, lock_y), (lock_x + 5, lock_y + 8), config.ORANGE, -1)
        cv2.circle(frame, (lock_x, lock_y), 4, config.ORANGE, 1, cv2.LINE_AA)

    cv2.putText(frame, "VOLUME", (x + 75, y + h - 20), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, config.CYAN, 1, cv2.LINE_AA)

def draw_gesture_badge(frame, gesture_name, app_name, alpha=1.0, scale=1.0):
    """
    Composes an animated gesture name overlay.
    """
    fh, fw = frame.shape[:2]
    w, h = int(300 * scale), int(80 * scale)
    x = (fw - w) // 2
    y = fh - h - 50
    
    if alpha < 1.0:
        overlay = frame.copy()
        draw_glass_panel(overlay, x, y, w, h)
        
        # Text and status
        txt = f"{gesture_name}"
        cv2.putText(overlay, txt, (x + 20, y + 45), cv2.FONT_HERSHEY_SIMPLEX, 1.2 * scale, config.WHITE, 2, cv2.LINE_AA)
        
        # App indicator
        dot_color = config.GRAY
        if "spotify" in app_name.lower(): dot_color = config.GREEN_NEON
        elif "youtube" in app_name.lower(): dot_color = config.PINK
        elif "chrome" in app_name.lower(): dot_color = config.CYAN
        
        cv2.circle(overlay, (x + w - 30, y + 25), int(6 * scale), dot_color, -1, cv2.LINE_AA)
        cv2.putText(overlay, app_name, (x + w - 120, y + 60), cv2.FONT_HERSHEY_SIMPLEX, 0.4 * scale, config.PURPLE, 1, cv2.LINE_AA)
        
        cv2.addWeighted(overlay, alpha, frame, 1 - alpha, 0, frame)
    else:
        draw_glass_panel(frame, x, y, w, h)
        cv2.putText(frame, gesture_name, (x + 20, y + 45), cv2.FONT_HERSHEY_SIMPLEX, 1.2 * scale, config.WHITE, 2, cv2.LINE_AA)
        
        dot_color = config.GRAY
        if "spotify" in app_name.lower(): dot_color = config.GREEN_NEON
        elif "youtube" in app_name.lower(): dot_color = config.PINK
        
        cv2.circle(frame, (x + w - 30, y + 25), int(6 * scale), dot_color, -1, cv2.LINE_AA)

def draw_hand_skeleton(frame, landmarks, velocity_map=None):
    """
    Render order (back to front):
    1. Palm connections
    2. Finger bones
    3. Landmark joints
    4. Active tip markers (4 and 8)
    """
    if not landmarks: return
    
    # Finger connection pairs
    connections = [
        (0, 1), (1, 2), (2, 3), (3, 4),    # Thumb
        (0, 5), (5, 6), (6, 7), (7, 8),    # Index
        (9, 10), (10, 11), (11, 12),       # Middle
        (13, 14), (14, 15), (15, 16),       # Ring
        (17, 18), (18, 19), (19, 20),      # Pinky
        (0, 5), (5, 9), (9, 13), (13, 17), (0, 17) # Palm
    ]
    
    # 1 & 2: Bones (Glow Lines)
    for p1_id, p2_id in connections:
        p1 = landmarks[p1_id]
        p2 = landmarks[p2_id]
        color = config.PURPLE if p1_id in [0, 5, 9, 13, 17] and p2_id in [0, 5, 9, 13, 17] else config.CYAN
        draw_glow_line(frame, p1, p2, color, layers=3)
        
    # 3: Joints
    for i, pt in enumerate(landmarks):
        rad = 3
        if velocity_map and i in velocity_map:
            rad = int(3 + velocity_map[i] * 10)
        
        color = config.WHITE
        if i in [4, 8]: # Tips
            color = config.PINK
            draw_glow_circle(frame, pt, rad + 2, color, layers=4)
        else:
            cv2.circle(frame, pt, rad, color, -1, cv2.LINE_AA)

def draw_metrics_bar(frame, fps, latency_ms, cpu_pct):
    """
    Top-right corner glass panel
    """
    fh, fw = frame.shape[:2]
    w, h = 280, 40
    x, y = fw - w - 20, 20
    
    draw_glass_panel(frame, x, y, w, h)
    
    fps_color = config.GREEN_NEON
    if fps < 30: fps_color = config.ORANGE
    if fps < 20: fps_color = config.PINK
    
    metrics_txt = f"FPS: {int(fps)}  |  LAT: {int(latency_ms)}ms  |  CPU: {int(cpu_pct)}%"
    cv2.putText(frame, metrics_txt, (x + 15, y + 25), cv2.FONT_HERSHEY_SIMPLEX, 0.4, fps_color, 1, cv2.LINE_AA)

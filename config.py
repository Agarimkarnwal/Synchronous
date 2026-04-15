# ── Cyberpunk Palette ───────────────────────────────
CYAN        = (255, 217,   0)   # BGR for #00D9FF
PURPLE      = (237,  58, 124)   # BGR for #7C3AED
PINK        = (110,   0, 255)   # BGR for #FF006E
DARK        = ( 46,  26,  26)   # BGR for #1A1A2E
GREEN_NEON  = ( 20, 255,  57)   # BGR for #39FF14
ORANGE      = ( 53, 107, 255)   # BGR for #FF6B35
WHITE       = (255, 255, 255)
GRAY        = (128, 128, 128)

# ── Glow Engine ─────────────────────────────────────
GLOW_LAYERS      = 5             # number of blur passes
GLOW_ALPHA_START = 0.6           # outermost layer opacity
GLOW_ALPHA_DECAY = 0.75          # multiplier per layer
GLOW_THICKNESS_START = 12        # outermost stroke width

# ── Glass Panels ────────────────────────────────────
GLASS_BLUR_KERNEL  = (25, 25)
GLASS_ALPHA        = 0.15        # white tint strength
GLASS_BORDER_ALPHA = 0.6

# ── Motion Trail ────────────────────────────────────
TRAIL_LENGTH       = 12          # deque maxlen
TRAIL_LANDMARKS    = [0, 4, 8]   # wrist + both tips only
TRAIL_ALPHA_START  = 0.8
TRAIL_ALPHA_DECAY  = 0.85

# ── Radial Gauge ────────────────────────────────────
GAUGE_CENTER       = (107, 107)  # local coords
GAUGE_RADIUS       = 80
GAUGE_THICKNESS    = 8
GAUGE_START_ANGLE  = 135         # degrees
GAUGE_SWEEP        = 270         # degrees of travel

# ── Gesture Popup Animator ──────────────────────────
POPUP_FRAMES_IN    = 8           # scale-up frames
POPUP_FRAMES_HOLD  = 30          # static display frames
POPUP_FRAMES_OUT   = 8           # fade-out frames
POPUP_SCALE_START  = 0.4         # begins at 40% size

# ── Gesture Engine ──────────────────────────────────
PINCH_THRESHOLD    = 0.05        # normalized distance
SWIPE_THRESHOLD    = 0.018       # normalized per-frame
SWIPE_WINDOW       = 6           # frames
SWIPE_COOLDOWN     = 45          # frames

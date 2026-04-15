import cv2
import time
import sys
import ctypes
from collections import deque

from hand_tracker import HandTracker
from volume_controller import VolumeController
from gesture_mapper import GestureVolumeMapper
from hud_renderer import HUDRenderer
from window_manager import WindowManager
from media_command_executor import MediaCommandExecutor



class App:
    """Entry point orchestrator — owns all objects and runs the main loop."""

    # Cooldowns (seconds) — fist/mute repeats after this; media gestures are edge-only
    COOLDOWN_FIST  = 0.6
    COOLDOWN_MEDIA = 0.8

    # Discrete gestures that lock out the volume slider while held
    DISCRETE_GESTURES = {"V_SIGN", "FIST", "THUMBS_UP", "THUMBS_DOWN"}

    def __init__(self):
        """Initializes all components and webcam."""
        self.hand_tracker       = HandTracker()
        self.volume_controller  = VolumeController()
        self.gesture_mapper     = GestureVolumeMapper()
        self.window_manager     = WindowManager()
        self.media_executor     = MediaCommandExecutor()

        self.__cap = cv2.VideoCapture(0)
        self.__cap.set(cv2.CAP_PROP_FRAME_WIDTH,  640)
        self.__cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

        frame_w = int(self.__cap.get(cv2.CAP_PROP_FRAME_WIDTH))  or 640
        frame_h = int(self.__cap.get(cv2.CAP_PROP_FRAME_HEIGHT)) or 480

        self.hud_renderer = HUDRenderer(frame_w, frame_h)
        self.__running    = False

        # FPS rolling buffer
        self.__fps_buffer: deque[float] = deque(maxlen=10)

        # Per-gesture independent cooldown timestamps
        self.__last_fist_time  : float = 0.0
        self.__last_media_time : float = 0.0

        # Track previous gesture for edge-detection (fire only on transition)
        self.__prev_gesture: str = ""

    # ------------------------------------------------------------------ #
    #  Finger-state helpers
    # ------------------------------------------------------------------ #

    @staticmethod
    def __fingers_state(lm: list[tuple[int, int]]) -> dict:
        """
        Returns a dict with boolean states for each finger/thumb.

        Finger 'up'  →  tip Y  <  pip Y  (tip is higher on screen)
        Thumb  'up'  →  tip X  >  ip X   (right hand mirror view)
                     or tip X  <  ip X   (left hand mirror view)
        Thumb 'raised' (for thumbs-up/down) → tip Y vs MCP Y
        """
        # Determine handedness heuristically from palm orientation
        # In mirrored view: for right hand, wrist (0) is to the left of pinky (17)
        is_right = lm[0][0] < lm[17][0]

        index_up = lm[8][1]  < lm[6][1]
        mid_up   = lm[12][1] < lm[10][1]
        ring_up  = lm[16][1] < lm[14][1]
        pinky_up = lm[20][1] < lm[18][1]

        # Thumb sideways state (used for SLIDER detection, not thumbs-up/down)
        if is_right:
            thumb_open = lm[4][0] > lm[3][0]
        else:
            thumb_open = lm[4][0] < lm[3][0]

        # Thumb up/down: compare tip Y with thumb MCP (landmark 2)
        thumb_pointing_up   = lm[4][1] < lm[2][1]   # tip ABOVE mcp → thumbs-up
        thumb_pointing_down = lm[4][1] > lm[3][1] and lm[3][1] > lm[2][1]  # cascading downward

        fingers_up_count = sum([index_up, mid_up, ring_up, pinky_up])

        return {
            "index_up":           index_up,
            "mid_up":             mid_up,
            "ring_up":            ring_up,
            "pinky_up":           pinky_up,
            "thumb_open":         thumb_open,
            "thumb_pointing_up":  thumb_pointing_up,
            "thumb_pointing_down": thumb_pointing_down,
            "fingers_up_count":   fingers_up_count,
        }

    def __detect_gesture(self, lm: list[tuple[int, int]]) -> str:
        """
        Classifies the current hand pose into one of:
          V_SIGN | FIST | THUMBS_UP | THUMBS_DOWN | SLIDER
        Uses pure landmark geometry — no ML.
        """
        s = self.__fingers_state(lm)
        fc = s["fingers_up_count"]

        # ✌️  V-sign: index + middle up, ring + pinky down
        if s["index_up"] and s["mid_up"] and not s["ring_up"] and not s["pinky_up"]:
            return "V_SIGN"

        # 👊 Fist: all four fingers curled (thumb state doesn't matter here)
        if fc == 0 and not s["thumb_open"]:
            # Distinguish thumbs-up / thumbs-down from fist
            if s["thumb_pointing_up"]:
                return "THUMBS_UP"
            if s["thumb_pointing_down"]:
                return "THUMBS_DOWN"
            return "FIST"

        # Default: treat as volume slider
        return "SLIDER"

    # ------------------------------------------------------------------ #
    #  Main loop
    # ------------------------------------------------------------------ #

    def run(self) -> None:
        """Reads frames, maps gestures, fires actions, renders HUD."""
        self.__running = True
        last_volume_set: float = self.volume_controller.get_volume()
        current_gesture_label: str = ""

        while self.__running:
            t0 = time.perf_counter()

            success, frame = self.__cap.read()
            if not success:
                continue

            landmarks = self.hand_tracker.find_landmarks(frame)

            if landmarks:
                self.hand_tracker.draw_landmarks(frame, landmarks)

                # ── Gesture detection (must happen before slider) ─────
                detected = self.__detect_gesture(landmarks)
                now      = time.perf_counter()
                is_new_gesture = (detected != self.__prev_gesture)

                # ── Volume slider — disabled while a discrete gesture
                #    is active so it doesn't fight with media keys ──────
                if detected not in self.DISCRETE_GESTURES:
                    smoothed_vol = self.gesture_mapper.compute(landmarks)
                    if abs(smoothed_vol - last_volume_set) > 0.01:
                        self.volume_controller.set_volume(smoothed_vol)
                        last_volume_set = smoothed_vol
                else:
                    # Keep last known volume while gesture is held
                    smoothed_vol = last_volume_set

                # ── Discrete gesture actions (fired on ENTRY only) ─────
                if detected == "V_SIGN":
                    current_gesture_label = "✌ Play / Pause"
                    # Fire once when gesture first appears (edge detection)
                    if is_new_gesture:
                        app_name = self.window_manager.focus_media_application()
                        if app_name: time.sleep(0.3)
                        self.media_executor.execute_play_pause(app_name)
                        self.__last_media_time = now

                elif detected == "FIST":
                    current_gesture_label = "👊 Mute"
                    # Mute can repeat (useful toggle) — still cooldown-gated
                    if is_new_gesture or (now - self.__last_fist_time > self.COOLDOWN_FIST):
                        self.media_executor.execute_mute()
                        self.__last_fist_time = now

                elif detected == "THUMBS_UP":
                    current_gesture_label = "👍 Next Track"
                    if is_new_gesture:
                        app_name = self.window_manager.focus_media_application()
                        if app_name: time.sleep(0.3)
                        self.media_executor.execute_next_track(app_name)
                        self.__last_media_time = now

                elif detected == "THUMBS_DOWN":
                    current_gesture_label = "👎 Prev Track"
                    if is_new_gesture:
                        app_name = self.window_manager.focus_media_application()
                        if app_name: time.sleep(0.3)
                        self.media_executor.execute_prev_track(app_name)
                        self.__last_media_time = now

                else:  # SLIDER
                    current_gesture_label = "🤏 Volume Slider"

                self.__prev_gesture = detected

                # ── HUD drawing ───────────────────────────────────────
                self.hud_renderer.draw_finger_line(
                    frame, landmarks[4], landmarks[8],
                    self.gesture_mapper.last_distance
                )
                self.hud_renderer.draw_volume_bar(frame, smoothed_vol)
                self.hud_renderer.draw_gesture_label(frame, current_gesture_label)

            # ── FPS counter (always drawn) ────────────────────────────
            dt = time.perf_counter() - t0
            fps = 1.0 / dt if dt > 0 else 30.0
            self.__fps_buffer.append(fps)
            avg_fps = sum(self.__fps_buffer) / len(self.__fps_buffer)
            self.hud_renderer.draw_fps(frame, avg_fps)

            cv2.imshow("Gesture Volume Controller", frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                self.shutdown()
                break

    def shutdown(self) -> None:
        """Releases camera and destroys all OpenCV windows."""
        self.__running = False
        self.__cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    app = App()
    app.run()

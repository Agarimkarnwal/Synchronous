import cv2
import time
import sys
import psutil
from collections import deque

import config
from hand_tracker import HandTracker
from volume_controller import VolumeController
from gesture_mapper import GestureMapper
from trail_engine import TrailEngine
from hud.animator import GestureAnimator
from hud.components import (
    draw_volume_panel, 
    draw_gesture_badge, 
    draw_hand_skeleton, 
    draw_metrics_bar
)
from window_manager import WindowManager
from media_command_executor import MediaCommandExecutor

class App:
    """
    Main Orchestrator for the Spectacular Gesture Media Controller.
    Implements a state-driven, Z-layered rendering pipeline.
    """

    def __init__(self):
        # 1. Initialize Engines
        self.hand_tracker      = HandTracker()
        self.volume_controller = VolumeController()
        self.gesture_mapper    = GestureMapper()
        self.window_manager    = WindowManager()
        self.media_executor    = MediaCommandExecutor()
        
        # 2. Initialize HUD Systems
        self.trail_engine      = TrailEngine()
        self.animator          = GestureAnimator()
        
        # 3. Hardware / Video
        self.__cap = cv2.VideoCapture(0)
        self.__cap.set(cv2.CAP_PROP_FRAME_WIDTH,  640)
        self.__cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        
        self.__running = False
        self.__fps_buffer = deque(maxlen=20)
        self.__last_metrics_check = 0
        self.__current_cpu = 0
        self.__current_app = "None"

    def __process_media_event(self, event, app_name):
        """Map logical events to media commands and trigger UI animations."""
        if not event: return
        
        self.animator.trigger(event.replace("_", " "), app_name)
        
        # Execute actual OS command
        if app_name: time.sleep(0.1) # Small focus delay
        
        if event == "SWIPE_RIGHT":
            self.media_executor.execute_next_track(app_name)
        elif event == "SWIPE_LEFT":
            self.media_executor.execute_prev_track(app_name)
        # Expansion for other events can go here

    def run(self) -> None:
        """The core Z-Layer Rendering Pipeline."""
        self.__running = True
        last_vol = self.volume_controller.get_volume()
        
        print("🚀 Spectacular Gesture Controller is LIVE.")
        print("Press 'q' to exit.")

        while self.__running:
            t_start = time.perf_counter()

            # [0] Raw Webcam frame
            success, frame = self.__cap.read()
            if not success: continue

            # [CV Processing]
            landmarks, velocity_map = self.hand_tracker.find_landmarks(frame)
            current_vol, media_event = self.gesture_mapper.process(landmarks)
            
            # Application Focus Detection (sampled every 2 seconds for performance)
            now = time.time()
            if now - self.__last_metrics_check > 2.0:
                self.__current_app = self.window_manager.focus_media_application() or "Unknown"
                self.__current_cpu = psutil.cpu_percent()
                self.__last_metrics_check = now

            # Sync with System Volume
            if abs(current_vol - last_vol) > 0.005:
                self.volume_controller.set_volume(current_vol)
                last_vol = current_vol

            # Handle Events
            if media_event:
                self.__process_media_event(media_event, self.__current_app)

            # [1] Motion Trails
            self.trail_engine.update(landmarks)
            self.trail_engine.draw(frame)

            # [2] Hand Skeleton
            if landmarks:
                draw_hand_skeleton(frame, landmarks, velocity_map)

            # [3] Glass panels (Volume & Metrics)
            draw_volume_panel(frame, current_vol, is_locked=False)
            
            # [4] Gauge + text
            # (Handled inside draw_volume_panel in this architecture)
            
            # [Metrics]
            latency = (time.perf_counter() - t_start) * 1000
            self.__fps_buffer.append(1.0 / (time.perf_counter() - t_start) if time.perf_counter() != t_start else 30)
            avg_fps = sum(self.__fps_buffer) / len(self.__fps_buffer)
            draw_metrics_bar(frame, avg_fps, latency, self.__current_cpu)

            # [5] Gesture Popup (Top layer)
            if self.animator.is_active:
                self.animator.tick()
                draw_gesture_badge(frame, self.animator.gesture_name, 
                                   self.animator.app_name, 
                                   self.animator.alpha, 
                                   self.animator.scale)

            cv2.imshow("Spectacular Gesture Controller", frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

        self.shutdown()

    def shutdown(self) -> None:
        self.__running = False
        self.__cap.release()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    app = App()
    app.run()

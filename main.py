import cv2
import time
import sys
import psutil
from collections import deque
from PyQt6.QtCore import QThread, pyqtSignal, Qt
from PyQt6.QtWidgets import QApplication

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

from ui.main_window import GestureControlPro
from ui.camera_widget import CameraWidget

class GestureWorker(QThread):
    """
    The background engine. Handles webcam, vision, and gesture logic.
    Communicates with the UI via high-frequency signals.
    """
    frame_ready = pyqtSignal(object)
    stats_ready = pyqtSignal(dict)
    gesture_fired = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self._running = True
        
        # 1. Initialize logic engines
        self.hand_tracker      = HandTracker()
        self.volume_controller = VolumeController()
        self.gesture_mapper    = GestureMapper()
        self.window_manager    = WindowManager()
        self.media_executor    = MediaCommandExecutor()
        
        # 2. Visual systems
        self.trail_engine      = TrailEngine()
        self.animator          = GestureAnimator()
        
        self.__fps_buffer = deque(maxlen=20)
        self.__last_metrics_check = 0
        self.__current_cpu = 0
        self.__current_app = "None"
        self.__current_media_title = "None"

    def run(self):
        cap = cv2.VideoCapture(0)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        
        last_vol = self.volume_controller.get_volume()

        while self._running:
            t_start = time.perf_counter()
            success, frame = cap.read()
            if not success: continue

            # Vision Pipeline
            landmarks, velocity_map = self.hand_tracker.find_landmarks(frame)
            current_vol, media_event = self.gesture_mapper.process(landmarks)
            
            # App/Stat sampling
            now = time.time()
            if now - self.__last_metrics_check > 2.0:
                self.__current_app = self.window_manager.find_active_media_app() or "System"
                self.__current_cpu = psutil.cpu_percent()
                self.__last_metrics_check = now

            # Commands
            if abs(current_vol - last_vol) > 0.005:
                self.volume_controller.set_volume(current_vol)
                last_vol = current_vol

            if media_event:
                self.animator.trigger(media_event.replace("_", " "), self.__current_app)
                # (Actual execution here or via signals if preferred)
                if media_event == "SWIPE_RIGHT": self.media_executor.execute_next_track(self.__current_app)
                elif media_event == "SWIPE_LEFT": self.media_executor.execute_prev_track(self.__current_app)
                elif media_event == "TOGGLE_PLAY": self.media_executor.execute_play_pause(self.__current_app)
                elif media_event == "TOGGLE_MUTE": self.media_executor.execute_mute()

            # Rendering (The worker still renders the 'raw' HUD onto the frame for efficient sharing)
            self.trail_engine.update(landmarks)
            self.trail_engine.draw(frame)
            if landmarks:
                draw_hand_skeleton(frame, landmarks, velocity_map)

            # Signal out the data
            latency = (time.perf_counter() - t_start) * 1000
            self.__fps_buffer.append(1.0 / (time.perf_counter() - t_start) if time.perf_counter() != t_start else 30)
            avg_fps = sum(self.__fps_buffer) / len(self.__fps_buffer)

            # Emit Frame
            self.frame_ready.emit(frame)
            
            # Emit Stats
            self.stats_ready.emit({
                'fps': avg_fps,
                'lat': latency,
                'cpu': self.__current_cpu,
                'gesture': media_event or "NONE",
                'app': self.__current_app,
                'title': "Gesture Active" if landmarks else "Watching..."
            })

        cap.release()

    def stop(self):
        self._running = False
        self.wait()

def main():
    app = QApplication(sys.argv)
    
    # 1. Create Main Window
    window = GestureControlPro()
    
    # 2. Add Camera Widget explicitly (replacing placeholder)
    cam_widget = CameraWidget()
    window.video_layout.addWidget(cam_widget)
    
    # 3. Setup Worker
    worker = GestureWorker()
    worker.frame_ready.connect(cam_widget.update_frame)
    worker.stats_ready.connect(window.update_ui_from_worker)
    
    window.show()
    worker.start()
    
    ret = app.exec()
    worker.stop()
    sys.exit(ret)

if __name__ == "__main__":
    main()

import cv2
import time
import sys
import psutil
import base64
from collections import deque
from PyQt6.QtCore import QThread, pyqtSignal, Qt
from PyQt6.QtWidgets import QApplication

import config
from hand_tracker import HandTracker
from volume_controller import VolumeController
from gesture_mapper import GestureMapper
from window_manager import WindowManager
from media_command_executor import MediaCommandExecutor
from ui.main_window import GestureControlPro

class GestureWorker(QThread):
    """
    Kinetic Pro v2.0 Background Engine.
    Handles high-speed vision processing and pipes data to the Nebula UI.
    """
    frame_ready = pyqtSignal(str) # Base64
    stats_ready = pyqtSignal(dict)
    gesture_fired = pyqtSignal(str, str) # Name, App

    def __init__(self):
        super().__init__()
        self._running = True
        
        # Core Engines
        self.hand_tracker      = HandTracker()
        self.volume_controller = VolumeController()
        self.gesture_mapper    = GestureMapper()
        self.window_manager    = WindowManager()
        self.media_executor    = MediaCommandExecutor()
        
        # Perf buffers
        self.__fps_buffer = deque(maxlen=20)
        self.__last_stat_emit = 0
        self.__stat_throttle = 1.0 / 30.0 # 30 FPS stats
        
        # Cached states
        self.__current_cpu = 0
        self.__current_app = "None"
        self.__last_app_check = 0

    def run(self):
        cap = cv2.VideoCapture(0)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        
        last_vol = self.volume_controller.get_volume()

        while self._running:
            t_start = time.perf_counter()
            success, frame = cap.read()
            if not success: continue

            # 1. Vision Pipeline
            landmarks, velocity_map = self.hand_tracker.find_landmarks(frame)
            current_vol, media_event = self.gesture_mapper.process(landmarks)
            
            # 2. Performance Sampling
            now = time.time()
            if now - self.__last_app_check > 3.0:
                self.__current_app = self.window_manager.find_active_media_app() or "System"
                self.__current_cpu = psutil.cpu_percent()
                self.__last_app_check = now

            # 3. Media Commands
            if abs(current_vol - last_vol) > 0.005:
                self.volume_controller.set_volume(current_vol)
                last_vol = current_vol

            if media_event:
                self.gesture_fired.emit(media_event.replace("_", " "), self.__current_app)
                # Execute Commands
                if   media_event == "SWIPE_RIGHT": self.media_executor.execute_next_track(self.__current_app)
                elif media_event == "SWIPE_LEFT":  self.media_executor.execute_prev_track(self.__current_app)
                elif media_event == "TOGGLE_PLAY": self.media_executor.execute_play_pause(self.__current_app)
                elif media_event == "TOGGLE_MUTE": self.media_executor.execute_mute()

            # 4. Feed Preparation (OvenCV -> Base64)
            # Optional: Draw minimal skeleton on frame for 'zero-latency' visual feedback
            # Using pure web-based SVG might be slightly slower, so we'll do a hybrid.
            _, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 80])
            b64_frame = base64.b64encode(buffer).decode('utf-8')
            self.frame_ready.emit(b64_frame)

            # 5. Stats Throttling
            if now - self.__last_stat_emit > self.__stat_throttle:
                latency = (time.perf_counter() - t_start) * 1000
                self.__fps_buffer.append(1.0 / (time.perf_counter() - t_start) if time.perf_counter() != t_start else 30)
                avg_fps = sum(self.__fps_buffer) / len(self.__fps_buffer)
                
                self.stats_ready.emit({
                    'fps': avg_fps,
                    'lat': latency,
                    'cpu': self.__current_cpu,
                    'gesture': media_event or "NONE",
                    'app': self.__current_app,
                    'title': "Gesture Active" if landmarks else "Watching...",
                    'volume': current_vol
                })
                self.__last_stat_emit = now

        cap.release()

    def stop(self):
        self._running = False
        self.wait()

def main():
    app = QApplication(sys.argv)
    
    # 1. Create Main Window (WebEngine Host)
    window = GestureControlPro()
    
    # 2. Setup Worker
    worker = GestureWorker()
    
    # 3. Connect signals via window's bridge methods
    worker.frame_ready.connect(window.update_camera_frame)
    worker.stats_ready.connect(window.update_ui_from_worker)
    worker.gesture_fired.connect(window.trigger_gesture_feedback)
    
    window.show()
    worker.start()
    
    ret = app.exec()
    worker.stop()
    sys.exit(ret)

if __name__ == "__main__":
    main()

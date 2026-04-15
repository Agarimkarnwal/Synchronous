import time
import sys
import ctypes
import logging
from pynput.keyboard import Controller, Key

logger = logging.getLogger(__name__)

# Native Media Virtual Keys
VK_MEDIA_PLAY_PAUSE = 0xB3
VK_MEDIA_NEXT_TRACK = 0xB0
VK_MEDIA_PREV_TRACK = 0xB1
VK_VOLUME_MUTE      = 0xAD

_INPUT_KEYBOARD = 1
_KEYEVENTF_EXTENDEDKEY = 0x0001
_KEYEVENTF_KEYUP = 0x0002

class _KEYBDINPUT(ctypes.Structure):
    _fields_ = [
        ('wVk',         ctypes.c_ushort),
        ('wScan',       ctypes.c_ushort),
        ('dwFlags',     ctypes.c_ulong),
        ('time',        ctypes.c_ulong),
        ('dwExtraInfo', ctypes.POINTER(ctypes.c_ulong)),
    ]

class _INPUT(ctypes.Structure):
    class _I(ctypes.Union):
        _fields_ = [('ki', _KEYBDINPUT)]
    _anonymous_ = ('_i',)
    _fields_ = [('type', ctypes.c_ulong), ('_i', _I)]

def send_native_media_key(vk_code: int) -> None:
    if sys.platform != 'win32':
        return
    wScan = ctypes.windll.user32.MapVirtualKeyW(vk_code, 0)
    press   = _INPUT(type=_INPUT_KEYBOARD)
    press.ki = _KEYBDINPUT(wVk=vk_code, wScan=wScan, dwFlags=_KEYEVENTF_EXTENDEDKEY, time=0,
                            dwExtraInfo=ctypes.pointer(ctypes.c_ulong(0)))
    release   = _INPUT(type=_INPUT_KEYBOARD)
    release.ki = _KEYBDINPUT(wVk=vk_code, wScan=wScan, dwFlags=_KEYEVENTF_EXTENDEDKEY | _KEYEVENTF_KEYUP, time=0,
                              dwExtraInfo=ctypes.pointer(ctypes.c_ulong(0)))
    arr = (_INPUT * 2)(press, release)
    ctypes.windll.user32.SendInput(2, arr, ctypes.sizeof(_INPUT))

class MediaCommandExecutor:
    """Executes media commands using multiple strategies."""
    
    def __init__(self):
        self.keyboard = Controller()

    def execute_play_pause(self, app_name: str) -> bool:
        if app_name == "YouTube":
            logger.info("Using spacebar shortcut for YouTube Play/Pause")
            self.keyboard.press(Key.space)
            self.keyboard.release(Key.space)
            return True
        else:
            logger.info(f"Using native media key for Play/Pause. (App: {app_name})")
            send_native_media_key(VK_MEDIA_PLAY_PAUSE)
            return True

    def execute_next_track(self, app_name: str) -> bool:
        if app_name == "YouTube":
            logger.info("Using Shift+N shortcut for YouTube Next Track")
            with self.keyboard.pressed(Key.shift):
                self.keyboard.press('n')
                self.keyboard.release('n')
            return True
        else:
            logger.info("Using native media key for Next Track")
            send_native_media_key(VK_MEDIA_NEXT_TRACK)
            return True

    def execute_prev_track(self, app_name: str) -> bool:
        if app_name == "YouTube":
            logger.info("Using Shift+P shortcut for YouTube Prev Track")
            with self.keyboard.pressed(Key.shift):
                self.keyboard.press('p')
                self.keyboard.release('p')
            return True
        else:
            logger.info("Using native media key for Prev Track")
            send_native_media_key(VK_MEDIA_PREV_TRACK)
            return True

    def execute_mute(self) -> bool:
        logger.info("Using native media key for Mute")
        send_native_media_key(VK_VOLUME_MUTE)
        return True

"""通知与音效模块"""
import threading
import winsound
from typing import Optional


try:
    from win10toast import ToastNotifier
    _toaster = ToastNotifier()
except ImportError:
    _toaster = None


class NotifyManager:
    def __init__(self, config_manager):
        self._cfg = config_manager.config

    def notify(self, title: str, message: str) -> None:
        if not self._cfg.notification_enabled:
            return
        try:
            if _toaster:
                _toaster.show_toast(title, message, duration=10, threaded=True)
        except Exception:
            pass

    def play_sound(self, frequency: int = 1000, duration: int = 500) -> None:
        if not self._cfg.sound_enabled:
            return
        try:
            winsound.Beep(frequency, duration)
        except Exception:
            pass

    def finish_alert(self, mode_label: str) -> None:
        """计时结束时的组合提醒"""
        self.notify("番茄钟", f"{mode_label} 结束！")
        # 三声提示音
        def _beeps():
            for freq in (1000, 1200, 1000):
                self.play_sound(freq, 300)
        threading.Thread(target=_beeps, daemon=True).start()

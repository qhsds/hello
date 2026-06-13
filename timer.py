"""核心计时器逻辑"""
import time
import threading
from enum import Enum
from typing import Callable, Optional


class TimerMode(Enum):
    WORK = ("专注中", "#e74c3c")
    SHORT_BREAK = ("短休息", "#2ecc71")
    LONG_BREAK = ("长休息", "#3498db")

    def __init__(self, label: str, color: str):
        self.label = label
        self.color = color


class PomodoroTimer:
    def __init__(self, config):
        self._cfg = config
        self._mode = TimerMode.WORK
        self._remaining = self.total_seconds
        self._running = False
        self._thread: Optional[threading.Thread] = None
        self._pomodoro_count = 0

        self.on_tick: Optional[Callable[[int, str], None]] = None
        self.on_finish: Optional[Callable[[TimerMode], None]] = None
        self.on_state_change: Optional[Callable[[bool], None]] = None

    @property
    def total_seconds(self) -> int:
        if self._mode == TimerMode.WORK:
            return self._cfg.work_minutes * 60
        elif self._mode == TimerMode.SHORT_BREAK:
            return self._cfg.short_break_minutes * 60
        return self._cfg.long_break_minutes * 60

    @property
    def mode(self) -> TimerMode:
        return self._mode

    @property
    def mode_label(self) -> str:
        return self._mode.label

    @property
    def mode_color(self) -> str:
        return self._mode.color

    @property
    def is_running(self) -> bool:
        return self._running

    @property
    def pomodoro_count(self) -> int:
        return self._pomodoro_count

    @property
    def remaining_seconds(self) -> int:
        return self._remaining

    def formatted_time(self) -> str:
        m, s = divmod(self._remaining, 60)
        return f"{m:02d}:{s:02d}"

    def start(self) -> None:
        if self._running:
            return
        self._running = True
        if self.on_state_change:
            self.on_state_change(True)
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()

    def pause(self) -> None:
        self._running = False
        if self.on_state_change:
            self.on_state_change(False)

    def reset(self) -> None:
        was_running = self._running
        self._running = False
        self._remaining = self.total_seconds
        if self.on_tick:
            self.on_tick(self._remaining, self.formatted_time())
        if was_running and self.on_state_change:
            self.on_state_change(False)

    def skip(self) -> None:
        self._running = False
        self._remaining = 0
        if self.on_tick:
            self.on_tick(0, self.formatted_time())
        self._finish()

    def _loop(self) -> None:
        while self._running and self._remaining > 0:
            if self.on_tick:
                self.on_tick(self._remaining, self.formatted_time())
            time.sleep(1)
            self._remaining -= 1

        if self._remaining <= 0 and self._running:
            if self.on_tick:
                self.on_tick(0, self.formatted_time())
            self._finish()

    def _finish(self) -> None:
        self._running = False
        finished_mode = self._mode
        was_work = finished_mode == TimerMode.WORK
        if was_work:
            self._pomodoro_count += 1

        self._switch_mode()

        if self.on_finish:
            self.on_finish(finished_mode)

        if was_work and self._cfg.auto_start_break:
            self.start()
        elif not was_work and self._cfg.auto_start_work:
            self.start()

        if self.on_state_change:
            self.on_state_change(self._running)

    def _switch_mode(self) -> None:
        if self._mode == TimerMode.WORK:
            if self._pomodoro_count % self._cfg.long_break_interval == 0:
                self._mode = TimerMode.LONG_BREAK
            else:
                self._mode = TimerMode.SHORT_BREAK
        else:
            self._mode = TimerMode.WORK
        self._remaining = self.total_seconds
        if self.on_tick:
            self.on_tick(self._remaining, self.formatted_time())

    def set_mode(self, mode: TimerMode) -> None:
        if self._running:
            return
        self._mode = mode
        self._remaining = self.total_seconds
        if self.on_tick:
            self.on_tick(self._remaining, self.formatted_time())

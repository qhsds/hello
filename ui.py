"""Tkinter UI 界面"""
import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional

from config import ConfigManager
from timer import PomodoroTimer, TimerMode
from tasks import TaskManager
from stats import StatsManager
from notify import NotifyManager


class TomatoClockUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("番茄钟")
        self.root.geometry("420x650")
        self.root.resizable(False, False)
        self._center_window()

        # 管理器
        self.config_mgr = ConfigManager()
        self.task_mgr = TaskManager()
        self.stats_mgr = StatsManager()
        self.notify_mgr = NotifyManager(self.config_mgr)

        # 计时器
        self.timer = PomodoroTimer(self.config_mgr.config)
        self.timer.on_tick = self._on_tick
        self.timer.on_finish = self._on_finish
        self.timer.on_state_change = self._on_state_change

        # 样式
        self._setup_styles()
        self._build_ui()
        self._update_task_display()
        self._on_tick(self.timer.remaining_seconds, self.timer.formatted_time())

    def _center_window(self):
        self.root.update_idletasks()
        w, h = 420, 650
        x = (self.root.winfo_screenwidth() - w) // 2
        y = (self.root.winfo_screenheight() - h) // 2
        self.root.geometry(f"{w}x{h}+{x}+{y}")

    def _setup_styles(self):
        self.colors = {
            "bg": "#f8f9fa",
            "card": "#ffffff",
            "text": "#2c3e50",
            "subtext": "#7f8c8d",
            "primary": "#e74c3c",
            "accent": "#3498db",
            "green": "#2ecc71",
        }
        self.root.configure(bg=self.colors["bg"])

    def _build_ui(self):
        # ========== 顶部：当前任务 ==========
        top_frame = tk.Frame(self.root, bg=self.colors["bg"])
        top_frame.pack(fill=tk.X, padx=20, pady=(15, 5))

        tk.Label(top_frame, text="当前任务", font=("Microsoft YaHei", 10),
                 bg=self.colors["bg"], fg=self.colors["subtext"]).pack(anchor=tk.W)

        self.task_label = tk.Label(top_frame, text="未选择任务", font=("Microsoft YaHei", 14, "bold"),
                                   bg=self.colors["bg"], fg=self.colors["text"])
        self.task_label.pack(anchor=tk.W, pady=(2, 0))

        # ========== 模式标签 ==========
        self.mode_label = tk.Label(self.root, text=self.timer.mode_label,
                                   font=("Microsoft YaHei", 12),
                                   bg=self.colors["bg"], fg=self.timer.mode_color)
        self.mode_label.pack(pady=(5, 0))

        # ========== 倒计时大数字 ==========
        self.time_label = tk.Label(self.root, text="25:00",
                                   font=("Microsoft YaHei", 64, "bold"),
                                   bg=self.colors["bg"], fg=self.colors["text"])
        self.time_label.pack(pady=10)

        # 进度条
        self.progress_var = tk.DoubleVar(value=100)
        self.progress = ttk.Progressbar(self.root, variable=self.progress_var,
                                        maximum=100, length=360, mode="determinate")
        self.progress.pack(pady=(0, 10))

        # ========== 控制按钮 ==========
        btn_frame = tk.Frame(self.root, bg=self.colors["bg"])
        btn_frame.pack(pady=5)

        self.btn_start = tk.Button(btn_frame, text="开始", font=("Microsoft YaHei", 12),
                                   width=8, command=self._toggle_timer,
                                   bg=self.colors["primary"], fg="white",
                                   activebackground="#c0392b", relief=tk.FLAT,
                                   cursor="hand2")
        self.btn_start.pack(side=tk.LEFT, padx=5)

        tk.Button(btn_frame, text="跳过", font=("Microsoft YaHei", 12),
                  width=6, command=self._skip_timer,
                  bg=self.colors["subtext"], fg="white",
                  relief=tk.FLAT, cursor="hand2").pack(side=tk.LEFT, padx=5)

        tk.Button(btn_frame, text="重置", font=("Microsoft YaHei", 12),
                  width=6, command=self._reset_timer,
                  bg=self.colors["accent"], fg="white",
                  relief=tk.FLAT, cursor="hand2").pack(side=tk.LEFT, padx=5)

        # ========== 模式切换 ==========
        mode_frame = tk.Frame(self.root, bg=self.colors["bg"])
        mode_frame.pack(pady=10)

        for mode, label, color in [
            (TimerMode.WORK, "专注", self.colors["primary"]),
            (TimerMode.SHORT_BREAK, "短休", self.colors["green"]),
            (TimerMode.LONG_BREAK, "长休", self.colors["accent"]),
        ]:
            btn = tk.Button(mode_frame, text=label, font=("Microsoft YaHei", 10),
                            width=8, command=lambda m=mode: self._set_mode(m),
                            bg=color, fg="white", relief=tk.FLAT, cursor="hand2")
            btn.pack(side=tk.LEFT, padx=4)

        # ========== Notebook 页签 ==========
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)

        # --- 任务页 ---
        self.task_tab = tk.Frame(self.notebook, bg=self.colors["bg"])
        self.notebook.add(self.task_tab, text="任务")
        self._build_task_tab()

        # --- 统计页 ---
        self.stats_tab = tk.Frame(self.notebook, bg=self.colors["bg"])
        self.notebook.add(self.stats_tab, text="统计")
        self._build_stats_tab()

        # --- 设置页 ---
        self.settings_tab = tk.Frame(self.notebook, bg=self.colors["bg"])
        self.notebook.add(self.settings_tab, text="设置")
        self._build_settings_tab()

        # 底部计数
        self.count_label = tk.Label(self.root, text="今日完成: 0 个番茄",
                                    font=("Microsoft YaHei", 10),
                                    bg=self.colors["bg"], fg=self.colors["subtext"])
        self.count_label.pack(pady=(0, 10))
        self._refresh_count_label()

    # ==================== 任务页 ====================
    def _build_task_tab(self):
        input_frame = tk.Frame(self.task_tab, bg=self.colors["bg"])
        input_frame.pack(fill=tk.X, pady=(10, 5), padx=5)

        self.task_entry = tk.Entry(input_frame, font=("Microsoft YaHei", 11),
                                   relief=tk.FLAT, highlightthickness=1,
                                   highlightcolor=self.colors["accent"])
        self.task_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=5)
        self.task_entry.bind("<Return>", lambda e: self._add_task())

        tk.Button(input_frame, text="+", font=("Microsoft YaHei", 12, "bold"),
                  width=3, command=self._add_task,
                  bg=self.colors["accent"], fg="white",
                  relief=tk.FLAT, cursor="hand2").pack(side=tk.LEFT, padx=(5, 0))

        # 任务列表容器
        list_container = tk.Frame(self.task_tab, bg=self.colors["card"],
                                  highlightbackground="#ddd", highlightthickness=1)
        list_container.pack(fill=tk.BOTH, expand=True, pady=5, padx=5)

        self.task_list_frame = tk.Frame(list_container, bg=self.colors["card"])
        self.task_list_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        self._refresh_task_list()

    def _refresh_task_list(self):
        for w in self.task_list_frame.winfo_children():
            w.destroy()

        tasks = self.task_mgr.all_tasks()
        if not tasks:
            tk.Label(self.task_list_frame, text="暂无任务，请在上方添加",
                     font=("Microsoft YaHei", 10), bg=self.colors["card"],
                     fg=self.colors["subtext"]).pack(pady=20)
            return

        for task in tasks:
            row = tk.Frame(self.task_list_frame, bg=self.colors["card"])
            row.pack(fill=tk.X, pady=2)

            is_current = (task.id == self.task_mgr.current_task().id if self.task_mgr.current_task() else False)
            fg_color = self.colors["primary"] if is_current else self.colors["text"]

            name_lbl = tk.Label(row, text=f"{'▶ ' if is_current else ''}{task.name} ({task.pomodoros})",
                                font=("Microsoft YaHei", 11), bg=self.colors["card"],
                                fg=fg_color, anchor=tk.W)
            name_lbl.pack(side=tk.LEFT, fill=tk.X, expand=True)
            name_lbl.bind("<Button-1>", lambda e, tid=task.id: self._select_task(tid))

            tk.Button(row, text="✕", font=("Microsoft YaHei", 9),
                      width=2, command=lambda tid=task.id: self._delete_task(tid),
                      bg=self.colors["card"], fg=self.colors["subtext"],
                      relief=tk.FLAT, cursor="hand2").pack(side=tk.RIGHT)

    def _add_task(self):
        name = self.task_entry.get().strip()
        if name:
            self.task_mgr.add(name)
            self.task_entry.delete(0, tk.END)
            self._refresh_task_list()

    def _delete_task(self, task_id: str):
        self.task_mgr.delete(task_id)
        self._refresh_task_list()
        self._update_task_display()

    def _select_task(self, task_id: str):
        self.task_mgr.set_current(task_id)
        self._refresh_task_list()
        self._update_task_display()

    def _update_task_display(self):
        task = self.task_mgr.current_task()
        if task:
            self.task_label.config(text=task.name)
        else:
            self.task_label.config(text="未选择任务")

    # ==================== 统计页 ====================
    def _build_stats_tab(self):
        card = tk.Frame(self.stats_tab, bg=self.colors["card"],
                        highlightbackground="#ddd", highlightthickness=1)
        card.pack(fill=tk.BOTH, expand=True, padx=5, pady=10)

        inner = tk.Frame(card, bg=self.colors["card"])
        inner.pack(padx=15, pady=15, fill=tk.BOTH, expand=True)

        # 今日
        self.stat_today = tk.Label(inner, text="今日完成: 0 个番茄 (0 分钟)",
                                   font=("Microsoft YaHei", 12, "bold"),
                                   bg=self.colors["card"], fg=self.colors["text"], anchor=tk.W)
        self.stat_today.pack(fill=tk.X, pady=5)

        # 总计
        self.stat_total = tk.Label(inner, text="累计完成: 0 个番茄 (0 分钟)",
                                   font=("Microsoft YaHei", 11),
                                   bg=self.colors["card"], fg=self.colors["subtext"], anchor=tk.W)
        self.stat_total.pack(fill=tk.X, pady=5)

        # 本周
        tk.Label(inner, text="本周趋势", font=("Microsoft YaHei", 11, "bold"),
                 bg=self.colors["card"], fg=self.colors["text"], anchor=tk.W).pack(fill=tk.X, pady=(15, 5))

        self.week_frame = tk.Frame(inner, bg=self.colors["card"])
        self.week_frame.pack(fill=tk.X)

        self._refresh_stats()

    def _refresh_stats(self):
        today_cnt = self.stats_mgr.today_count()
        today_min = self.stats_mgr.today_minutes()
        self.stat_today.config(text=f"今日完成: {today_cnt} 个番茄 ({today_min} 分钟)")

        total_cnt = self.stats_mgr.total_count()
        total_min = self.stats_mgr.total_minutes()
        self.stat_total.config(text=f"累计完成: {total_cnt} 个番茄 ({total_min} 分钟)")

        for w in self.week_frame.winfo_children():
            w.destroy()

        counts = self.stats_mgr.week_counts()
        labels = self.stats_mgr.week_days_labels()
        max_cnt = max(counts) if max(counts) > 0 else 1

        for i, (day, cnt) in enumerate(zip(labels, counts)):
            col = tk.Frame(self.week_frame, bg=self.colors["card"])
            col.pack(side=tk.LEFT, expand=True)

            bar_height = int((cnt / max_cnt) * 60) if max_cnt else 0
            bar_color = self.colors["primary"] if cnt > 0 else "#e0e0e0"
            bar = tk.Frame(col, bg=bar_color, width=24, height=max(bar_height, 4))
            bar.pack(pady=(0, 4))

            tk.Label(col, text=day, font=("Microsoft YaHei", 9),
                     bg=self.colors["card"], fg=self.colors["subtext"]).pack()
            tk.Label(col, text=str(cnt), font=("Microsoft YaHei", 9, "bold"),
                     bg=self.colors["card"], fg=self.colors["text"]).pack()

    # ==================== 设置页 ====================
    def _build_settings_tab(self):
        card = tk.Frame(self.settings_tab, bg=self.colors["card"],
                        highlightbackground="#ddd", highlightthickness=1)
        card.pack(fill=tk.BOTH, expand=True, padx=5, pady=10)

        inner = tk.Frame(card, bg=self.colors["card"])
        inner.pack(padx=15, pady=15, fill=tk.BOTH, expand=True)

        cfg = self.config_mgr.config

        def make_spin(parent, label, var_from, min_v=1, max_v=120):
            f = tk.Frame(parent, bg=self.colors["card"])
            f.pack(fill=tk.X, pady=6)
            tk.Label(f, text=label, font=("Microsoft YaHei", 11),
                     bg=self.colors["card"], fg=self.colors["text"], width=16, anchor=tk.W).pack(side=tk.LEFT)
            sp = tk.Spinbox(f, from_=min_v, to=max_v, width=6, font=("Microsoft YaHei", 11),
                            textvariable=var_from)
            sp.pack(side=tk.LEFT)
            tk.Label(f, text="分钟", font=("Microsoft YaHei", 10),
                     bg=self.colors["card"], fg=self.colors["subtext"]).pack(side=tk.LEFT, padx=(3, 0))

        self.v_work = tk.IntVar(value=cfg.work_minutes)
        make_spin(inner, "专注时长", self.v_work)

        self.v_short = tk.IntVar(value=cfg.short_break_minutes)
        make_spin(inner, "短休息时长", self.v_short)

        self.v_long = tk.IntVar(value=cfg.long_break_minutes)
        make_spin(inner, "长休息时长", self.v_long)

        self.v_interval = tk.IntVar(value=cfg.long_break_interval)
        make_spin(inner, "长休息间隔", self.v_interval, 1, 10)

        # 开关
        def make_check(parent, label, var):
            tk.Checkbutton(parent, text=label, font=("Microsoft YaHei", 11),
                           bg=self.colors["card"], fg=self.colors["text"],
                           selectcolor=self.colors["card"], variable=var,
                           activebackground=self.colors["card"]).pack(anchor=tk.W, pady=4)

        self.v_sound = tk.BooleanVar(value=cfg.sound_enabled)
        make_check(inner, "启用提示音", self.v_sound)

        self.v_notify = tk.BooleanVar(value=cfg.notification_enabled)
        make_check(inner, "启用桌面通知", self.v_notify)

        self.v_auto_break = tk.BooleanVar(value=cfg.auto_start_break)
        make_check(inner, "专注结束后自动开始休息", self.v_auto_break)

        self.v_auto_work = tk.BooleanVar(value=cfg.auto_start_work)
        make_check(inner, "休息结束后自动开始专注", self.v_auto_work)

        # 保存按钮
        tk.Button(inner, text="保存设置", font=("Microsoft YaHei", 12),
                  command=self._save_settings,
                  bg=self.colors["accent"], fg="white",
                  relief=tk.FLAT, cursor="hand2").pack(pady=(20, 0))

    def _save_settings(self):
        self.config_mgr.update(
            work_minutes=self.v_work.get(),
            short_break_minutes=self.v_short.get(),
            long_break_minutes=self.v_long.get(),
            long_break_interval=self.v_interval.get(),
            sound_enabled=self.v_sound.get(),
            notification_enabled=self.v_notify.get(),
            auto_start_break=self.v_auto_break.get(),
            auto_start_work=self.v_auto_work.get(),
        )
        messagebox.showinfo("设置", "设置已保存")
        self.timer.reset()
        self._on_tick(self.timer.remaining_seconds, self.timer.formatted_time())
        self.mode_label.config(text=self.timer.mode_label, fg=self.timer.mode_color)

    # ==================== 计时器事件 ====================
    def _on_tick(self, remaining: int, formatted: str):
        self.time_label.config(text=formatted)
        total = self.timer.total_seconds
        pct = (remaining / total) * 100 if total else 0
        self.progress_var.set(pct)

    def _on_finish(self, finished_mode):
        self.notify_mgr.finish_alert(finished_mode.label)

        if finished_mode == TimerMode.WORK:
            task = self.task_mgr.current_task()
            task_name = task.name if task else "未命名任务"
            self.task_mgr.increment_pomodoro()
            self.stats_mgr.record(task_name, self.config_mgr.config.work_minutes)
            self._refresh_task_list()
            self._refresh_stats()
            self._refresh_count_label()

        self.mode_label.config(text=self.timer.mode_label, fg=self.timer.mode_color)
        self._on_tick(self.timer.remaining_seconds, self.timer.formatted_time())
        self.btn_start.config(text="开始")

    def _on_state_change(self, running: bool):
        self.btn_start.config(text="暂停" if running else "开始")

    def _toggle_timer(self):
        if self.timer.is_running:
            self.timer.pause()
        else:
            self.timer.start()

    def _skip_timer(self):
        if self.timer.is_running:
            self.timer.skip()

    def _reset_timer(self):
        self.timer.reset()

    def _set_mode(self, mode: TimerMode):
        self.timer.set_mode(mode)
        self.mode_label.config(text=self.timer.mode_label, fg=self.timer.mode_color)

    def _refresh_count_label(self):
        cnt = self.stats_mgr.today_count()
        self.count_label.config(text=f"今日完成: {cnt} 个番茄")

    def run(self):
        self.root.mainloop()

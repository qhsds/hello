"""统计模块"""
from datetime import datetime
from typing import Dict, List
from collections import defaultdict

from persistence import data_path, load_json, save_json


class StatsManager:
    DATA_PATH = data_path("stats.json")

    def __init__(self):
        self._records: List[Dict] = []
        self.load()

    def load(self) -> None:
        self._records = load_json(self.DATA_PATH, [])

    def save(self) -> None:
        save_json(self.DATA_PATH, self._records)

    def record(self, task_name: str, work_minutes: int, mode: str = "work") -> None:
        self._records.append({
            "task": task_name,
            "minutes": work_minutes,
            "mode": mode,
            "timestamp": datetime.now().isoformat(),
        })
        self.save()

    def _work_records(self) -> List[Dict]:
        return [r for r in self._records if r.get("mode") == "work"]

    def _today_str(self) -> str:
        return datetime.now().date().isoformat()

    def today_count(self) -> int:
        today = self._today_str()
        return sum(1 for r in self._work_records() if r.get("timestamp", "").startswith(today))

    def today_minutes(self) -> int:
        today = self._today_str()
        return sum(r.get("minutes", 0) for r in self._work_records() if r.get("timestamp", "").startswith(today))

    def week_counts(self) -> List[int]:
        """返回最近7天每天的番茄数"""
        now = datetime.now().date()
        counts = [0] * 7
        for r in self._work_records():
            ts = r.get("timestamp", "")
            try:
                d = datetime.fromisoformat(ts).date()
            except ValueError:
                continue
            diff = (now - d).days
            if 0 <= diff < 7:
                counts[6 - diff] += 1
        return counts

    def total_count(self) -> int:
        return len(self._work_records())

    def total_minutes(self) -> int:
        return sum(r.get("minutes", 0) for r in self._work_records())

    def week_days_labels(self) -> List[str]:
        days = ["一", "二", "三", "四", "五", "六", "日"]
        today = datetime.now().weekday()
        return [days[(today - 6 + i) % 7] for i in range(7)]

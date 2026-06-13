"""任务管理模块"""
import uuid
from dataclasses import dataclass, field, asdict
from typing import List, Optional
from datetime import datetime

from persistence import data_path, load_json, save_json


@dataclass
class Task:
    id: str
    name: str
    pomodoros: int = 0
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())


class TaskManager:
    DATA_PATH = data_path("tasks.json")

    def __init__(self):
        self._tasks: List[Task] = []
        self._current_task_id: Optional[str] = None
        self.load()

    def load(self) -> None:
        raw_list = load_json(self.DATA_PATH, [])
        self._tasks = [Task(**item) for item in raw_list]
        current = next((t for t in self._tasks if getattr(t, "is_current", False)), None)
        if current:
            self._current_task_id = current.id

    def save(self) -> None:
        data = []
        for t in self._tasks:
            d = asdict(t)
            d["is_current"] = (t.id == self._current_task_id)
            data.append(d)
        save_json(self.DATA_PATH, data)

    def add(self, name: str) -> Task:
        task = Task(id=str(uuid.uuid4())[:8], name=name.strip())
        self._tasks.append(task)
        self.save()
        return task

    def delete(self, task_id: str) -> bool:
        original_len = len(self._tasks)
        self._tasks = [t for t in self._tasks if t.id != task_id]
        if self._current_task_id == task_id:
            self._current_task_id = None
        if len(self._tasks) < original_len:
            self.save()
            return True
        return False

    def rename(self, task_id: str, new_name: str) -> bool:
        for t in self._tasks:
            if t.id == task_id:
                t.name = new_name.strip()
                self.save()
                return True
        return False

    def set_current(self, task_id: Optional[str]) -> bool:
        if task_id is None or any(t.id == task_id for t in self._tasks):
            self._current_task_id = task_id
            self.save()
            return True
        return False

    def current_task(self) -> Optional[Task]:
        if self._current_task_id:
            return next((t for t in self._tasks if t.id == self._current_task_id), None)
        return None

    def increment_pomodoro(self, task_id: Optional[str] = None) -> bool:
        tid = task_id or self._current_task_id
        if not tid:
            return False
        for t in self._tasks:
            if t.id == tid:
                t.pomodoros += 1
                self.save()
                return True
        return False

    def all_tasks(self) -> List[Task]:
        return list(self._tasks)

"""配置管理模块"""
from dataclasses import dataclass, asdict, fields
from typing import Dict, Any

from persistence import data_path, load_json, save_json


@dataclass
class AppConfig:
    work_minutes: int = 25
    short_break_minutes: int = 5
    long_break_minutes: int = 15
    auto_start_break: bool = False
    auto_start_work: bool = False
    sound_enabled: bool = True
    notification_enabled: bool = True
    long_break_interval: int = 4
    theme: str = "light"

    def _apply_dict(self, data: Dict[str, Any]) -> None:
        valid_keys = {f.name for f in fields(self)}
        for key, value in data.items():
            if key in valid_keys:
                setattr(self, key, value)


class ConfigManager:
    CONFIG_PATH = data_path("settings.json")

    def __init__(self):
        self._config = AppConfig()
        self.load()

    def load(self) -> None:
        data = load_json(self.CONFIG_PATH)
        if data is not None:
            self._config._apply_dict(data)

    def save(self) -> None:
        save_json(self.CONFIG_PATH, asdict(self._config))

    @property
    def config(self) -> AppConfig:
        return self._config

    def update(self, **kwargs) -> None:
        self._config._apply_dict(kwargs)
        self.save()

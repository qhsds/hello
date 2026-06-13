"""通用 JSON 持久化工具"""
import json
import os
from typing import Any, Optional


DATA_DIR = os.path.join(os.path.dirname(__file__), "data")


def data_path(filename: str) -> str:
    """返回数据目录中指定文件的完整路径"""
    return os.path.join(DATA_DIR, filename)


def load_json(path: str, default: Optional[Any] = None) -> Any:
    """从指定路径加载 JSON 文件，失败时返回默认值"""
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            pass
    return default


def save_json(path: str, data: Any) -> None:
    """将数据保存为 JSON 文件，自动创建目录"""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

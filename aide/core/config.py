"""Configuration management for aide."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml


class AideConfig:
    """aide project configuration."""

    DEFAULT_CONFIG = {
        "model": "gpt-4o",
        "agents": {
            "planner": {"temperature": 0.2, "max_iterations": 10},
            "coder": {"temperature": 0.1, "max_iterations": 30},
            "reviewer": {"temperature": 0.3, "max_iterations": 15},
            "tester": {"temperature": 0.1, "max_iterations": 20},
        },
        "tools": ["fs", "git", "shell", "search", "test_runner"],
        "verify": {
            "auto_test": True,
            "test_command": None,
            "lint_command": None,
        },
    }

    def __init__(self, path: str | Path | None = None):
        self.path = Path(path) if path else Path("aide.yaml")
        self._data: dict[str, Any] = dict(self.DEFAULT_CONFIG)
        if self.path.exists():
            with open(self.path) as f:
                loaded = yaml.safe_load(f) or {}
                self._deep_merge(self._data, loaded)

    def get(self, key: str, default: Any = None) -> Any:
        """Get a config value using dot notation."""
        parts = key.split(".")
        obj = self._data
        for part in parts:
            if isinstance(obj, dict) and part in obj:
                obj = obj[part]
            else:
                return default
        return obj

    def set(self, key: str, value: Any) -> None:
        """Set a config value using dot notation."""
        parts = key.split(".")
        obj = self._data
        for part in parts[:-1]:
            obj = obj.setdefault(part, {})
        obj[parts[-1]] = value

    def save(self) -> None:
        """Save configuration to file."""
        self.path.write_text(yaml.dump(self._data, default_flow_style=False))

    @staticmethod
    def _deep_merge(base: dict, override: dict) -> dict:
        for k, v in override.items():
            if k in base and isinstance(base[k], dict) and isinstance(v, dict):
                AideConfig._deep_merge(base[k], v)
            else:
                base[k] = v
        return base

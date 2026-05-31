"""Tests for configuration."""

import tempfile
from pathlib import Path

from aide.core.config import AideConfig


def test_default_config():
    cfg = AideConfig.__new__(AideConfig)
    cfg._data = dict(AideConfig.DEFAULT_CONFIG)
    cfg.path = Path("/tmp/test_aide.yaml")
    assert cfg.get("model") == "gpt-4o"
    assert cfg.get("agents.planner.temperature") == 0.2


def test_set_and_get():
    with tempfile.TemporaryDirectory() as tmpdir:
        cfg = AideConfig(Path(tmpdir) / "aide.yaml")
        cfg.set("model", "gpt-4o-mini")
        assert cfg.get("model") == "gpt-4o-mini"

"""Tests for the tool registry."""

import tempfile
from pathlib import Path

from aide.core.codebase import Codebase
from aide.core.tools import builtin_tools, ToolRegistry


def test_builtin_tools_registered():
    registry = builtin_tools()
    names = [t["name"] for t in registry.list_tools()]
    assert "read_file" in names
    assert "write_file" in names
    assert "search" in names
    assert "run_command" in names


def test_read_file_tool():
    with tempfile.TemporaryDirectory() as tmpdir:
        (Path(tmpdir) / "test.txt").write_text("hello world")
        repo = Codebase(tmpdir)
        registry = builtin_tools()
        result = registry.execute("read_file", {"path": "test.txt"}, repo)
        assert "hello world" in result


def test_unknown_tool():
    with tempfile.TemporaryDirectory() as tmpdir:
        repo = Codebase(tmpdir)
        registry = builtin_tools()
        result = registry.execute("nonexistent", {}, repo)
        assert "Error" in result


def test_openai_tools_format():
    registry = builtin_tools()
    tools = registry.as_openai_tools()
    assert len(tools) > 0
    assert tools[0]["type"] == "function"
    assert "name" in tools[0]["function"]

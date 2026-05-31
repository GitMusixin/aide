"""Tool registry and built-in tools for agents."""

from __future__ import annotations

import logging
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

from aide.core.codebase import Codebase

logger = logging.getLogger(__name__)


@dataclass
class Tool:
    """A tool that an agent can use."""

    name: str
    description: str
    fn: Callable[..., str]
    parameters: dict[str, Any] = field(default_factory=dict)


class ToolRegistry:
    """Registry of available tools for agents."""

    def __init__(self):
        self._tools: dict[str, Tool] = {}

    def register(self, tool: Tool) -> None:
        self._tools[tool.name] = tool

    def execute(self, name: str, args: dict[str, Any], repo: Codebase) -> str:
        tool = self._tools.get(name)
        if not tool:
            return f"Error: unknown tool '{name}'. Available: {list(self._tools.keys())}"
        try:
            return tool.fn(repo=repo, **args)
        except Exception as e:
            logger.error("Tool %s failed: %s", name, e)
            return f"Error: {e}"

    def list_tools(self) -> list[dict[str, Any]]:
        return [
            {"name": t.name, "description": t.description, "parameters": t.parameters}
            for t in self._tools.values()
        ]

    def as_openai_tools(self) -> list[dict[str, Any]]:
        """Format tools for OpenAI function calling."""
        return [
            {
                "type": "function",
                "function": {
                    "name": t.name,
                    "description": t.description,
                    "parameters": t.parameters,
                },
            }
            for t in self._tools.values()
        ]


# --- Built-in tools ---

def _read_file(repo: Codebase, path: str, **_: Any) -> str:
    content = repo.read(path)
    if not content:
        return f"File not found: {path}"
    return content


def _write_file(repo: Codebase, path: str, content: str, **_: Any) -> str:
    repo.write(path, content)
    return f"Wrote {len(content)} bytes to {path}"


def _search_code(repo: Codebase, query: str, max_results: int = 10, **_: Any) -> str:
    results = repo.search(query, max_results=max_results)
    if not results:
        return f"No results for '{query}'"
    lines = []
    for r in results:
        lines.append(f"\n**{r['file']}**")
        for m in r["matches"]:
            lines.append(f"  L{m['line']}: {m['text']}")
    return "\n".join(lines)


def _list_files(repo: Codebase, directory: str = ".", **_: Any) -> str:
    target = repo.root / directory
    if not target.exists():
        return f"Directory not found: {directory}"
    entries = sorted(target.iterdir(), key=lambda p: (not p.is_dir(), p.name))
    lines = []
    for e in entries:
        prefix = "d " if e.is_dir() else "f "
        lines.append(prefix + e.name)
    return "\n".join(lines)


def _run_command(repo: Codebase, command: str, timeout: int = 30, **_: Any) -> str:
    try:
        r = subprocess.run(
            command, shell=True, cwd=repo.root,
            capture_output=True, text=True, timeout=timeout,
        )
        output = r.stdout + r.stderr
        return f"(exit {r.returncode})\n{output[:2000]}"
    except subprocess.TimeoutExpired:
        return f"Command timed out after {timeout}s"


def _git_diff(repo: Codebase, **_: Any) -> str:
    try:
        import git
        g = git.Repo(repo.root)
        return g.git.diff("--stat") or "No changes"
    except Exception as e:
        return f"Git error: {e}"


def builtin_tools() -> ToolRegistry:
    """Create a registry with all built-in tools."""
    registry = ToolRegistry()
    registry.register(Tool(
        name="read_file",
        description="Read the contents of a file",
        fn=_read_file,
        parameters={"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]},
    ))
    registry.register(Tool(
        name="write_file",
        description="Write content to a file (creates or overwrites)",
        fn=_write_file,
        parameters={
            "type": "object",
            "properties": {"path": {"type": "string"}, "content": {"type": "string"}},
            "required": ["path", "content"],
        },
    ))
    registry.register(Tool(
        name="search",
        description="Search for text across all files in the codebase",
        fn=_search_code,
        parameters={
            "type": "object",
            "properties": {"query": {"type": "string"}, "max_results": {"type": "integer", "default": 10}},
            "required": ["query"],
        },
    ))
    registry.register(Tool(
        name="list_files",
        description="List files in a directory",
        fn=_list_files,
        parameters={"type": "object", "properties": {"directory": {"type": "string", "default": "."}}},
    ))
    registry.register(Tool(
        name="run_command",
        description="Execute a shell command and return its output",
        fn=_run_command,
        parameters={
            "type": "object",
            "properties": {"command": {"type": "string"}, "timeout": {"type": "integer", "default": 30}},
            "required": ["command"],
        },
    ))
    registry.register(Tool(
        name="git_diff",
        description="Show the current git diff (unstaged + staged changes)",
        fn=_git_diff,
        parameters={"type": "object", "properties": {}},
    ))
    return registry

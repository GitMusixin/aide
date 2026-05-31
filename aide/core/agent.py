"""Core agent with plan-execute-verify loop."""

from __future__ import annotations

import json
import logging
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from openai import OpenAI

from aide.core.codebase import Codebase
from aide.core.tools import ToolRegistry, builtin_tools

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are an autonomous coding agent. You operate in a plan → execute → verify cycle.

## Capabilities
- Read and analyze code files
- Edit files with surgical precision
- Run shell commands and tests
- Search codebases
- Git operations

## Rules
1. Always read relevant files before editing them.
2. Plan your approach before making changes.
3. After making changes, run tests to verify.
4. If tests fail, analyze the failure and fix it.
5. Provide a clear summary of what you did and why.
6. Be conservative: don't change more than necessary.

## Output Format
When you need to perform an action, output a JSON block:
```json
{"tool": "tool_name", "args": {...}}
```

When you are done, output:
```json
{"tool": "done", "args": {"summary": "...", "files_changed": [...]}}
```
"""


@dataclass
class AgentResult:
    """Result of an agent run."""

    summary: str = ""
    files_changed: list[str] = field(default_factory=list)
    tests_passed: bool | None = None
    steps: list[dict[str, Any]] = field(default_factory=list)
    duration_ms: float = 0
    tokens_used: int = 0


class Agent:
    """Autonomous coding agent with plan-execute-verify loop."""

    def __init__(
        self,
        model: str = "gpt-4o",
        api_key: str | None = None,
        base_url: str | None = None,
        max_iterations: int = 25,
        temperature: float = 0.1,
        tools: ToolRegistry | None = None,
    ):
        self.model = model
        self.client = OpenAI(api_key=api_key, base_url=base_url)
        self.max_iterations = max_iterations
        self.temperature = temperature
        self.tools = tools or builtin_tools()

    def run(
        self,
        task: str,
        repo: Codebase,
        *,
        verify: bool = True,
        context: dict[str, Any] | None = None,
    ) -> AgentResult:
        """Run an autonomous task against a codebase."""
        start = time.monotonic()
        result = AgentResult()

        messages = [
            {"role": "system", "content": self._build_system_prompt(repo)},
            {"role": "user", "content": self._build_task_prompt(task, repo, context)},
        ]

        for iteration in range(self.max_iterations):
            logger.info("Iteration %d/%d", iteration + 1, self.max_iterations)

            resp = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=self.temperature,
            )

            assistant_msg = resp.choices[0].message.content or ""
            messages.append({"role": "assistant", "content": assistant_msg})
            result.tokens_used += resp.usage.total_tokens if resp.usage else 0

            # Parse tool calls from response
            actions = self._extract_actions(assistant_msg)
            if not actions:
                # No tool call, treat as final response
                result.summary = assistant_msg
                break

            for action in actions:
                tool_name = action.get("tool", "")
                tool_args = action.get("args", {})

                if tool_name == "done":
                    result.summary = tool_args.get("summary", "")
                    result.files_changed = tool_args.get("files_changed", [])
                    break

                # Execute tool
                tool_result = self.tools.execute(tool_name, tool_args, repo)
                result.steps.append({
                    "iteration": iteration,
                    "tool": tool_name,
                    "args": tool_args,
                    "result": str(tool_result)[:500],
                })

                messages.append({
                    "role": "user",
                    "content": f"Tool `{tool_name}` result:\n{tool_result}",
                })

            if result.summary:
                break

        # Verify
        if verify and result.files_changed:
            result.tests_passed = self._verify(repo)

        result.duration_ms = (time.monotonic() - start) * 1000
        return result

    def _build_system_prompt(self, repo: Codebase) -> str:
        tree = repo.tree(max_depth=2)
        file_list = list(repo.files.keys())[:50]
        return (
            f"{SYSTEM_PROMPT}\n\n"
            f"## Project Structure\n```\n{tree}\n```\n\n"
            f"## Files ({len(repo.files)} total)\n"
            + "\n".join(f"- {f}" for f in file_list)
        )

    def _build_task_prompt(
        self, task: str, repo: Codebase, context: dict[str, Any] | None
    ) -> str:
        parts = [f"## Task\n{task}"]
        if context:
            parts.append(f"## Additional Context\n{json.dumps(context, ensure_ascii=False)}")
        return "\n\n".join(parts)

    def _extract_actions(self, text: str) -> list[dict[str, Any]]:
        """Extract JSON tool calls from agent response."""
        actions = []
        in_json = False
        json_buf = []

        for line in text.split("\n"):
            if "```json" in line:
                in_json = True
                json_buf = []
            elif "```" in line and in_json:
                in_json = False
                try:
                    actions.append(json.loads("\n".join(json_buf)))
                except json.JSONDecodeError:
                    pass
            elif in_json:
                json_buf.append(line)

        return actions

    def _verify(self, repo: Codebase) -> bool:
        """Run tests to verify changes."""
        import subprocess

        # Auto-detect test command
        test_cmds = []
        if (repo.root / "pytest.ini").exists() or (repo.root / "pyproject.toml").exists():
            test_cmds.append(["python", "-m", "pytest", "-x", "--tb=short"])
        if (repo.root / "package.json").exists():
            test_cmds.append(["npm", "test"])
        if (repo.root / "pom.xml").exists():
            test_cmds.append(["mvn", "test", "-q"])

        for cmd in test_cmds:
            try:
                r = subprocess.run(
                    cmd, cwd=repo.root, capture_output=True, timeout=120
                )
                if r.returncode == 0:
                    return True
            except Exception as e:
                logger.warning("Test command failed: %s", e)

        return False

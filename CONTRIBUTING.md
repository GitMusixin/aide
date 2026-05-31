# Contributing to aide

We welcome contributions! Here's how to get started.

## Setup

```bash
git clone https://github.com/GitMusixin/aide.git
cd aide
pip install -e ".[dev]"
```

## Development Workflow

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/my-feature`
3. Make your changes
4. Run linting: `ruff check . && ruff format --check .`
5. Run tests: `pytest`
6. Submit a PR

## Architecture

- `aide/core/` — Core framework (agent, codebase, tools, orchestrator)
- `aide/agents/` — Specialized agent implementations
- `aide/tools/` — Additional tool implementations
- `aide/github/` — GitHub integration
- `aide/cli.py` — CLI interface

## Adding a New Tool

```python
from aide.core.tools import Tool, ToolRegistry

def my_tool(repo, param1: str, **_) -> str:
    # Your tool logic
    return "result"

tool = Tool(
    name="my_tool",
    description="Does something useful",
    fn=my_tool,
    parameters={
        "type": "object",
        "properties": {"param1": {"type": "string"}},
        "required": ["param1"],
    },
)
```

## Code Style

- Python 3.11+, type hints required
- `ruff` for linting and formatting
- Docstrings for all public APIs
- Tests for new functionality

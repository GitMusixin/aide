# Architecture

## Core Concepts

### Agent Loop
Every agent operates in a **plan → execute → verify** cycle:

1. **Plan**: Analyze the task and determine what actions to take
2. **Execute**: Use tools to make changes (file edits, shell commands, etc.)
3. **Verify**: Run tests and checks to confirm the changes work

### Codebase
The `Codebase` object provides:
- File tree scanning and indexing
- Content-aware file reading/writing
- Full-text search across all files
- Language detection

### Tools
Tools are composable capabilities that agents can use:
- `read_file` / `write_file` — File operations
- `search` — Code search (ripgrep-backed)
- `run_command` — Shell execution
- `git_diff` — Git integration
- `test_runner` — Automatic test execution

### Orchestrator
The orchestrator routes tasks to specialized agents:
- **PlannerAgent** — Breaks complex tasks into subtasks
- **CoderAgent** — Implements code changes
- **ReviewerAgent** — Reviews for quality and security
- **TesterAgent** — Writes and runs tests

## Design Decisions

- **JSON tool calls** over function calling for transparency and debuggability
- **Local-first** — works on any codebase without cloud dependencies
- **Composable** — agents, tools, and pipelines can be mixed freely
- **Safe by default** — dry-run mode, confirmation prompts, audit trail

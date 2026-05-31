"""CLI entry point for aide."""

from __future__ import annotations

import logging
import sys

import click
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

console = Console()


@click.group()
@click.option("--verbose", "-v", is_flag=True, help="Enable debug logging.")
@click.version_option(package_name="aide-agent")
def main(verbose: bool) -> None:
    """aide — Autonomous Intelligent Development Environment."""
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s %(levelname)-8s %(name)s: %(message)s",
        datefmt="%H:%M:%S",
    )


@main.command()
@click.argument("repo_path", type=click.Path(exists=True))
def scan(repo_path: str) -> None:
    """Scan a codebase and display its structure."""
    from aide.core.codebase import Codebase

    repo = Codebase(repo_path)
    console.print(Panel(repo.tree(), title="Project Structure", border_style="cyan"))

    table = Table(title=f"Files ({len(repo.files)} total)")
    table.add_column("File", style="cyan")
    table.add_column("Language", style="green")
    table.add_column("Lines", justify="right")
    table.add_column("Size", justify="right")

    for rel, f in sorted(repo.files.items()):
        table.add_row(rel, f.language, str(f.lines), f"{f.size:,} bytes")

    console.print(table)


@main.command()
@click.argument("repo_path", type=click.Path(exists=True))
@click.option("--task", "-t", required=True, help="Task description for the agent.")
@click.option("--model", "-m", default="gpt-4o", help="OpenAI model to use.")
@click.option("--verify/--no-verify", default=True, help="Run tests after changes.")
@click.option("--max-iterations", default=25, help="Maximum agent iterations.")
def run(repo_path: str, task: str, model: str, verify: bool, max_iterations: int) -> None:
    """Run an autonomous task against a codebase."""
    from aide.core.agent import Agent
    from aide.core.codebase import Codebase

    repo = Codebase(repo_path)
    console.print(f"[bold]Task:[/bold] {task}")
    console.print(f"[bold]Repo:[/bold] {repo_path} ({len(repo.files)} files)")
    console.print(f"[bold]Model:[/bold] {model}")

    agent = Agent(model=model, max_iterations=max_iterations)
    result = agent.run(task, repo, verify=verify)

    console.print(Panel(result.summary, title="Result", border_style="green"))
    if result.files_changed:
        console.print("[bold]Files changed:[/bold]")
        for f in result.files_changed:
            console.print(f"  - {f}")
    console.print(f"[dim]Completed in {result.duration_ms:.0f}ms, {result.tokens_used} tokens[/dim]")


@main.command()
@click.option("--staged", is_flag=True, help="Review staged changes only.")
@click.option("--model", "-m", default="gpt-4o", help="OpenAI model to use.")
@click.argument("repo_path", default=".", type=click.Path(exists=True))
def review(staged: bool, model: str, repo_path: str) -> None:
    """Review uncommitted changes."""
    from aide.core.agent import Agent
    from aide.core.codebase import Codebase

    repo = Codebase(repo_path)
    agent = Agent(model=model)

    task = "Review the staged changes" if staged else "Review all uncommitted changes"
    result = agent.run(
        f"{task}. Analyze for correctness, security issues, performance problems, "
        "and style. Provide actionable feedback.",
        repo=repo,
        verify=False,
    )

    console.print(Panel(result.summary, title="Code Review", border_style="yellow"))


@main.command()
@click.argument("repo_path", default=".", type=click.Path(exists=True))
def config(repo_path: str) -> None:
    """Show or initialize aide configuration."""
    from pathlib import Path
    import yaml

    config_path = Path(repo_path) / "aide.yaml"
    if config_path.exists():
        with open(config_path) as f:
            cfg = yaml.safe_load(f)
        console.print(Panel(str(cfg), title="aide.yaml", border_style="cyan"))
    else:
        default = {
            "model": "gpt-4o",
            "agents": {"planner": {"temperature": 0.2}, "coder": {"temperature": 0.1}},
            "verify": {"auto_test": True},
        }
        config_path.write_text(yaml.dump(default, default_flow_style=False))
        console.print(f"[green]Created {config_path}[/green]")


@main.command()
@click.argument("repo_path", default=".", type=click.Path(exists=True))
def codex(repo_path: str) -> None:
    """Interact with OpenAI Codex for code tasks."""
    console.print("[bold]Codex Integration[/bold]")
    console.print("Use: aide codex exec <repo> --task <task>")


if __name__ == "__main__":
    main()

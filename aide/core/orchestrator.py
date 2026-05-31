"""Multi-agent orchestrator and pipeline."""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Any

from aide.core.agent import Agent, AgentResult
from aide.core.codebase import Codebase

logger = logging.getLogger(__name__)


@dataclass
class PipelineStep:
    """A step in an agent pipeline."""

    name: str
    agent: Agent
    result: AgentResult | None = None


class Pipeline:
    """Sequential pipeline of specialized agents."""

    def __init__(self, agents: list[Agent], names: list[str] | None = None):
        if names is None:
            names = [f"step-{i}" for i in range(len(agents))]
        self.steps = [PipelineStep(name=n, agent=a) for n, a in zip(names, agents)]

    def run(
        self, task: str, repo: Codebase, verify: bool = True
    ) -> dict[str, Any]:
        """Run the pipeline sequentially, passing context between steps."""
        context: dict[str, Any] = {"task": task}
        results = {}

        for step in self.steps:
            logger.info("Pipeline step: %s", step.name)
            step.result = step.agent.run(
                task=task,
                repo=repo,
                verify=False,  # Only verify at the end
                context=context,
            )
            context[f"{step.name}_summary"] = step.result.summary
            context[f"{step.name}_files"] = step.result.files_changed
            results[step.name] = step.result

        # Final verification
        if verify:
            final = self.steps[-1].result
            if final and final.files_changed:
                final.tests_passed = self.steps[-1].agent._verify(repo)

        return {
            "steps": {name: r.summary for name, r in results.items() if r},
            "files_changed": list({
                f
                for step in self.steps
                if step.result
                for f in step.result.files_changed
            }),
        }

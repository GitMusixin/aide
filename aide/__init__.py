"""aide: Autonomous Intelligent Development Environment."""

__version__ = "0.4.0"

from aide.core.agent import Agent
from aide.core.codebase import Codebase
from aide.core.orchestrator import Pipeline
from aide.agents.planner import PlannerAgent
from aide.agents.coder import CoderAgent
from aide.agents.reviewer import ReviewerAgent
from aide.agents.tester import TesterAgent

__all__ = [
    "Agent",
    "Codebase",
    "Pipeline",
    "PlannerAgent",
    "CoderAgent",
    "ReviewerAgent",
    "TesterAgent",
]

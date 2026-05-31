"""Planner agent: breaks tasks into actionable subtasks."""

from __future__ import annotations

from aide.core.agent import Agent

PLANNER_SYSTEM = """You are a planning agent. Your job is to analyze a coding task and break it into clear, ordered subtasks.

For each subtask, specify:
1. What files need to be read/modified
2. What changes are needed
3. What tests should verify the change
4. Dependencies between subtasks

Output a structured plan as a numbered list."""

class PlannerAgent(Agent):
    """Agent specialized in task planning."""

    def __init__(self, **kwargs):
        super().__init__(temperature=0.2, **kwargs)

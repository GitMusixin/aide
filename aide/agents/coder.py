"""Coder agent: implements code changes."""

from __future__ import annotations

from aide.core.agent import Agent

class CoderAgent(Agent):
    """Agent specialized in code implementation."""

    def __init__(self, **kwargs):
        super().__init__(temperature=0.1, max_iterations=30, **kwargs)

"""Tester agent: writes and runs tests."""

from __future__ import annotations

from aide.core.agent import Agent

TESTER_SYSTEM = """You are a testing agent. Your job is to:
1. Analyze the code under test
2. Write comprehensive unit tests
3. Cover edge cases and error paths
4. Run the tests and fix any failures
5. Report coverage and gaps"""

class TesterAgent(Agent):
    """Agent specialized in test creation and execution."""

    def __init__(self, **kwargs):
        super().__init__(temperature=0.1, **kwargs)

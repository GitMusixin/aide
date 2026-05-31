"""Reviewer agent: reviews code for quality, security, and correctness."""

from __future__ import annotations

from aide.core.agent import Agent

REVIEWER_SYSTEM = """You are a code review agent. Analyze code changes for:
1. Correctness: Does the code do what it claims?
2. Security: Are there vulnerabilities, injection risks, or data leaks?
3. Performance: Are there unnecessary allocations, O(n^2) loops, or blocking calls?
4. Style: Does the code follow project conventions?
5. Tests: Are edge cases covered?

Be thorough but constructive. Prioritize issues by severity."""


class ReviewerAgent(Agent):
    """Agent specialized in code review."""

    def __init__(self, **kwargs):
        super().__init__(temperature=0.3, **kwargs)

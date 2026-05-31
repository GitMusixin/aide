"""Tests for agent (unit tests without OpenAI calls)."""

from aide.core.agent import AgentResult


def test_agent_result_defaults():
    result = AgentResult()
    assert result.summary == ""
    assert result.files_changed == []
    assert result.tests_passed is None
    assert result.duration_ms == 0


def test_agent_result_with_data():
    result = AgentResult(
        summary="Fixed the bug",
        files_changed=["src/auth.py", "tests/test_auth.py"],
        tests_passed=True,
        duration_ms=1500,
        tokens_used=2048,
    )
    assert len(result.files_changed) == 2
    assert result.tests_passed is True

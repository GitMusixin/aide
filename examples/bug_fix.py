"""Example: Autonomous bug fix with verification."""

from aide import Agent, Codebase

# Initialize
agent = Agent(model="gpt-4o")
repo = Codebase("./my-project")

# Describe the bug and let the agent fix it
result = agent.run(
    "The /api/users endpoint returns 500 when a query parameter 'page' is negative. "
    "Add input validation that clamps page to >= 1, and write a test for this edge case.",
    repo=repo,
    verify=True,
)

# Report
print("Summary:", result.summary)
print("Files changed:", result.files_changed)
print("Tests passed:", result.tests_passed)
print(f"Duration: {result.duration_ms:.0f}ms")

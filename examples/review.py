"""Example: Review uncommitted changes."""

from aide import Agent, Codebase

agent = Agent(model="gpt-4o")
repo = Codebase(".")

result = agent.run(
    "Review all uncommitted changes in this repository. "
    "Check for security issues, performance problems, and missing tests. "
    "Rate each finding as critical/warning/info.",
    repo=repo,
    verify=False,
)

print(result.summary)

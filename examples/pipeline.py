"""Example: Multi-agent pipeline for feature implementation."""

from aide import Pipeline, PlannerAgent, CoderAgent, ReviewerAgent

# Create a pipeline: plan → code → review
pipeline = Pipeline(
    agents=[PlannerAgent(), CoderAgent(), ReviewerAgent()],
    names=["planner", "coder", "reviewer"],
)

result = pipeline.run(
    "Add rate limiting to all /api/* endpoints using a sliding window algorithm. "
    "Store counters in Redis with a 1-minute TTL. Include unit tests.",
    repo=None,  # Replace with Codebase("./your-project")
    verify=True,
)

for step, summary in result["steps"].items():
    print(f"\n=== {step.upper()} ===")
    print(summary)

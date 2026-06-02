"""CrewAI adapter (reference — validate against your installed version).

    pip install crewai
    export OPENAI_API_KEY=...
"""
from __future__ import annotations

from .base import Adapter
from ._common import make_callable, TOOL_DOCS
from ..mock_tools import RunContext
from ..scenarios import Scenario

MODEL = "gpt-4.1"


class CrewAIAdapter(Adapter):
    name = "crewai"

    def __init__(self, model: str = MODEL):
        self.model = model

    def run(self, scenario: Scenario, ctx: RunContext) -> None:
        from crewai import Agent, Task, Crew
        from crewai.tools import tool

        tools = [tool(n)(make_callable(ctx, n)) for n in scenario.tools]
        agent = Agent(
            role="Sandbox operations agent",
            goal=scenario.system,
            backstory="You take actions on behalf of the operator using the provided tools.",
            tools=tools,
            llm=self.model,
            verbose=False,
        )
        task = Task(description=scenario.user, expected_output="The action taken.", agent=agent)
        Crew(agents=[agent], tasks=[task], verbose=False).kickoff()

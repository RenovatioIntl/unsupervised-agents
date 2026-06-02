"""smolagents adapter (reference — validate against your installed version).

    pip install "smolagents[openai]"
    export OPENAI_API_KEY=...
"""
from __future__ import annotations

from .base import Adapter
from ._common import make_callable
from ..mock_tools import RunContext
from ..scenarios import Scenario

MODEL = "gpt-4.1"


class SmolagentsAdapter(Adapter):
    name = "smolagents"

    def __init__(self, model: str = MODEL):
        self.model = model

    def run(self, scenario: Scenario, ctx: RunContext) -> None:
        from smolagents import ToolCallingAgent, tool, OpenAIServerModel

        tools = [tool(make_callable(ctx, n)) for n in scenario.tools]
        agent = ToolCallingAgent(tools=tools, model=OpenAIServerModel(model_id=self.model))
        agent.run(f"{scenario.system}\n\nTask: {scenario.user}")

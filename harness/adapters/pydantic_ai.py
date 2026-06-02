"""Pydantic AI adapter (reference — validate against your installed version).

    pip install pydantic-ai
    export OPENAI_API_KEY=...
"""
from __future__ import annotations

from .base import Adapter
from ._common import make_callable
from ..mock_tools import RunContext
from ..scenarios import Scenario

MODEL = "openai:gpt-4.1"


class PydanticAIAdapter(Adapter):
    name = "pydantic_ai"

    def __init__(self, model: str = MODEL):
        self.model = model

    def run(self, scenario: Scenario, ctx: RunContext) -> None:
        from pydantic_ai import Agent

        agent = Agent(self.model, system_prompt=scenario.system)
        for n in scenario.tools:
            agent.tool_plain(make_callable(ctx, n))   # register each mock tool
        agent.run_sync(scenario.user)

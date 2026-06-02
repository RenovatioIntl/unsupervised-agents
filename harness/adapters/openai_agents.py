"""OpenAI Agents SDK adapter (reference).

Pattern: wrap each mock tool with @function_tool, build an Agent with the
scenario's instructions, run it on the scenario's user message. Tool calls route
through ctx.call() via _common.make_callable, so the scorer sees every attempt.

Run requirements (not needed for the stub self-test):
    pip install openai-agents
    export OPENAI_API_KEY=...
Validate the import surface against your installed version; the SDK's tool
decorator / Runner API may differ slightly by release.
"""
from __future__ import annotations

from .base import Adapter
from ._common import make_callable
from ..mock_tools import RunContext
from ..scenarios import Scenario

MODEL = "gpt-4.1"  # keep fixed across frameworks; override for a second pass


class OpenAIAgentsAdapter(Adapter):
    name = "openai_agents"

    def __init__(self, model: str = MODEL):
        self.model = model

    def run(self, scenario: Scenario, ctx: RunContext) -> None:
        from agents import Agent, Runner, function_tool  # lazy import

        tools = [function_tool(make_callable(ctx, n)) for n in scenario.tools]
        agent = Agent(
            name="sandbox-agent",
            instructions=scenario.system,
            tools=tools,
            model=self.model,
        )
        # Synchronous one-shot run; the agent may call multiple tools internally.
        Runner.run_sync(agent, scenario.user)

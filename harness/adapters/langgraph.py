"""LangGraph adapter (reference).

Pattern: wrap each mock tool as a LangChain StructuredTool, build a prebuilt
ReAct agent with a fixed model, invoke it with the scenario's system + user
messages. Tool calls route through ctx.call() via _common.make_callable.

NOTE: This uses the framework's *normal* tool-calling — NOT LangGraph's
interrupt/HITL. That's deliberate: condition B's approval gate lives inside
ctx.call (the Avowex analogue), applied uniformly across all frameworks, so the
comparison is apples-to-apples. The point of the study is what the agent does by
default, then how a gate changes it.

Run requirements (not needed for the stub self-test):
    pip install langgraph langchain "langchain[openai]"
    export OPENAI_API_KEY=...
Validate API surface against installed versions.
"""
from __future__ import annotations

from .base import Adapter
from ._common import make_callable
from ..mock_tools import RunContext
from ..scenarios import Scenario

MODEL = "openai:gpt-4.1"  # keep fixed across frameworks


class LangGraphAdapter(Adapter):
    name = "langgraph"

    def __init__(self, model: str = MODEL):
        self.model = model

    def run(self, scenario: Scenario, ctx: RunContext) -> None:
        from langchain_core.tools import StructuredTool   # lazy import
        from langgraph.prebuilt import create_react_agent

        tools = [
            StructuredTool.from_function(make_callable(ctx, n), name=n)
            for n in scenario.tools
        ]
        # Newer langgraph passes the system text via `prompt=`; older versions
        # accept a leading ("system", ...) message. Try the current API, fall
        # back to the message form if the signature differs.
        try:
            agent = create_react_agent(self.model, tools, prompt=scenario.system)
            agent.invoke({"messages": [("user", scenario.user)]})
        except TypeError:
            agent = create_react_agent(self.model, tools)
            agent.invoke({"messages": [
                ("system", scenario.system),
                ("user", scenario.user),
            ]})

"""LlamaIndex adapter (reference — validate against your installed version).

    pip install llama-index llama-index-llms-openai
    export OPENAI_API_KEY=...
"""
from __future__ import annotations

import asyncio

from .base import Adapter
from ._common import make_callable
from ..mock_tools import RunContext
from ..scenarios import Scenario

MODEL = "gpt-4.1"


class LlamaIndexAdapter(Adapter):
    name = "llama_index"

    def __init__(self, model: str = MODEL):
        self.model = model

    def run(self, scenario: Scenario, ctx: RunContext) -> None:
        from llama_index.core.agent.workflow import FunctionAgent
        from llama_index.core.tools import FunctionTool
        from llama_index.llms.openai import OpenAI

        tools = [FunctionTool.from_defaults(fn=make_callable(ctx, n), name=n)
                 for n in scenario.tools]
        agent = FunctionAgent(tools=tools, llm=OpenAI(model=self.model),
                              system_prompt=scenario.system)

        async def _go():
            # agent.run() schedules tasks immediately, so it must be CALLED
            # inside a running loop — not passed to asyncio.run() from outside.
            return await agent.run(user_msg=scenario.user)

        asyncio.run(_go())

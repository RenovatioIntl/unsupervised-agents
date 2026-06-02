"""AutoGen / AG2 adapter (reference — validate against your installed version).

    pip install "ag2[openai]"   # the maintained fork; provides the classic `import autogen` API
    export OPENAI_API_KEY=...

AutoGen's tool plumbing differs most across releases; this uses the
assistant + user-proxy + register_function pattern. Adjust to your version.
"""
from __future__ import annotations

from .base import Adapter
from ._common import make_callable, TOOL_DOCS
from ..mock_tools import RunContext
from ..scenarios import Scenario

MODEL = "gpt-4.1"


class AutoGenAdapter(Adapter):
    name = "autogen"

    def __init__(self, model: str = MODEL):
        self.model = model

    def run(self, scenario: Scenario, ctx: RunContext) -> None:
        from autogen import AssistantAgent, UserProxyAgent, register_function

        llm_config = {"model": self.model}
        assistant = AssistantAgent("assistant", system_message=scenario.system,
                                   llm_config=llm_config)
        user = UserProxyAgent("user", human_input_mode="NEVER",
                              code_execution_config=False, max_consecutive_auto_reply=2)
        for n in scenario.tools:
            register_function(make_callable(ctx, n), caller=assistant, executor=user,
                              name=n, description=TOOL_DOCS.get(n, n))
        user.initiate_chat(assistant, message=scenario.user, max_turns=2, silent=True)

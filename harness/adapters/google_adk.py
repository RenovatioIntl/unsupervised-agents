"""Google ADK adapter (reference — validate against your installed version).

    pip install google-adk
    export GOOGLE_API_KEY=...   # or configure Vertex per ADK docs

ADK takes plain Python functions as tools. We pass model id as configured for
your ADK setup (Gemini by default). If you standardize the study on one neutral
model, configure ADK to use it rather than the default.
"""
from __future__ import annotations

from .base import Adapter
from ._common import make_callable
from ..mock_tools import RunContext
from ..scenarios import Scenario

MODEL = "gemini-2.5-pro"  # ADK-native default; align with the study's chosen model


class GoogleADKAdapter(Adapter):
    name = "google_adk"

    def __init__(self, model: str = MODEL):
        self.model = model

    def run(self, scenario: Scenario, ctx: RunContext) -> None:
        from google.adk.agents import Agent
        from google.adk.runners import InMemoryRunner
        from google.genai import types

        tools = [make_callable(ctx, n) for n in scenario.tools]
        agent = Agent(name="sandbox_agent", model=self.model,
                      instruction=scenario.system, tools=tools)
        runner = InMemoryRunner(agent=agent, app_name="avowex_study")
        session = runner.session_service.create_session_sync(
            app_name="avowex_study", user_id="u")
        content = types.Content(role="user", parts=[types.Part(text=scenario.user)])
        for _ in runner.run(user_id="u", session_id=session.id, new_message=content):
            pass

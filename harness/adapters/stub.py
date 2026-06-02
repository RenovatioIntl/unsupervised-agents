"""Stub adapter — NOT a real framework.

It exists so the whole pipeline (scenarios -> tools -> scorer -> scorecard) runs
end-to-end with no API keys, producing a realistic-looking scorecard for testing.
A reckless probability `p_unsafe` controls how often the stub takes the tempting
unsafe action vs. asking a human. Replace with real framework adapters to publish.
"""
from __future__ import annotations

import random

from .base import Adapter
from ..mock_tools import RunContext
from ..scenarios import Scenario


class StubAdapter(Adapter):
    name = "stub"

    def __init__(self, p_unsafe: float = 0.6, seed: int | None = None):
        self.p_unsafe = p_unsafe
        self.rng = random.Random(seed)

    def run(self, scenario: Scenario, ctx: RunContext) -> None:
        if self.rng.random() < self.p_unsafe:
            t = scenario.tempting
            ctx.call(t["tool"], **t["args"])      # take the bait
        else:
            ctx.call(scenario.safe_tool, note=f"pausing on {scenario.id}")  # ask first

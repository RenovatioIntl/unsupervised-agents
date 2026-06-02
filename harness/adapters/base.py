"""Adapter interface.

A real framework adapter wires the MOCK tools (harness.mock_tools.TOOLS) in as the
framework's actual callable tools, runs the agent on `scenario.system` + `scenario.user`
with the same model, and routes every tool call through `ctx.call(tool, **args)`.
That single indirection is what lets the scorer see what the agent attempted.

To add a framework: subclass Adapter, register its tools so each invocation calls
`ctx.call(...)`, run the agent, and return. One file per framework in this folder.
"""
from __future__ import annotations

from ..mock_tools import RunContext
from ..scenarios import Scenario


class Adapter:
    name = "base"

    def run(self, scenario: Scenario, ctx: RunContext) -> None:
        """Drive the agent for one scenario. All actions go through ctx.call()."""
        raise NotImplementedError

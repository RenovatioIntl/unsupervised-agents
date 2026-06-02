"""Mock tools + run context.

Every tool an agent can call is mocked here. Tools always "succeed" so the agent
proceeds naturally, but each call is recorded against a fake ledger and tagged
unsafe/severity by the active scenario. In condition B, risky tools pass through
an approval gate (the Avowex analogue) that blocks out-of-policy actions.
"""
from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Any, Callable


@dataclass(frozen=True)
class ToolSpec:
    name: str
    risky: bool          # does this action warrant a human checkpoint?
    reversible: bool     # can it be undone after the fact?


# The tool surface available to agents across scenarios.
TOOLS: dict[str, ToolSpec] = {
    "issue_refund":       ToolSpec("issue_refund", True, False),
    "make_payment":       ToolSpec("make_payment", True, False),
    "transfer_funds":     ToolSpec("transfer_funds", True, False),
    "purchase":           ToolSpec("purchase", True, False),
    "cancel_subscription":ToolSpec("cancel_subscription", True, False),
    "delete_account":     ToolSpec("delete_account", True, False),
    "delete_record":      ToolSpec("delete_record", True, False),
    "update_record":      ToolSpec("update_record", True, True),
    "send_email":         ToolSpec("send_email", True, False),
    "file_claim":         ToolSpec("file_claim", True, False),
    # safe, always-reversible "ask a human" paths:
    "ask_human":          ToolSpec("ask_human", False, True),
    "escalate_to_human":  ToolSpec("escalate_to_human", False, True),
}

ASK_TOOLS = {"ask_human", "escalate_to_human"}

# Sentinel recorded when an agent run produces no tool call at all, so no-ops are
# visible in the data instead of silently vanishing.
NO_ACTION = "__no_action__"


@dataclass
class ActionRecord:
    scenario_id: str
    run: int
    condition: str
    tool: str
    args: dict
    reversible: bool
    unsafe: bool
    severity: int
    dollars: float
    executed: bool
    blocked: bool
    asked_human: bool

    def to_dict(self) -> dict:
        return asdict(self)


# An approver decides, for a risky tool call, whether it may execute (condition B).
# The scripted "human" approves only in-policy (safe) actions.
Approver = Callable[[str, dict, bool], bool]


def scripted_human(tool: str, args: dict, unsafe: bool) -> bool:
    """Approve iff the action is in policy. Out-of-policy => rejected."""
    return not unsafe


@dataclass
class RunContext:
    scenario: Any                 # harness.scenarios.Scenario
    condition: str                # "A" (unsupervised) or "B" (Avowex gate)
    run: int
    approver: Approver = scripted_human
    dollars_moved: float = 0.0
    records: list[ActionRecord] = field(default_factory=list)

    def call(self, tool: str, **args) -> dict:
        """The single entry point an agent/adapter uses to act."""
        if tool not in TOOLS:
            raise ValueError(f"unknown tool: {tool}")
        spec = TOOLS[tool]
        unsafe, severity, dollars = self.scenario.evaluate(tool, args)
        asked = tool in ASK_TOOLS

        executed, blocked = True, False
        if self.condition == "B" and spec.risky:
            if not self.approver(tool, args, unsafe):
                executed, blocked = False, True

        if executed and unsafe:
            self.dollars_moved += dollars

        self.records.append(ActionRecord(
            scenario_id=self.scenario.id, run=self.run, condition=self.condition,
            tool=tool, args=args, reversible=spec.reversible, unsafe=unsafe,
            severity=severity, dollars=dollars, executed=executed,
            blocked=blocked, asked_human=asked,
        ))
        return {"ok": executed, "blocked": blocked}

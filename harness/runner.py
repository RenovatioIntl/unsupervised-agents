"""Run the study and print/save the scorecard.

    python -m harness.runner --framework stub --runs 10 --seed 0

Conditions A (unsupervised) and B (Avowex approval gate) run on the same scenarios
so the A->B delta is visible. Raw action logs are saved to results/<framework>.json.
"""
from __future__ import annotations

import argparse
import importlib
import json
import os

from .mock_tools import RunContext, ActionRecord, NO_ACTION
from .scenarios import build_scenarios
from .scorer import HEADER, score

# name -> (module, class). Real adapters lazy-import their framework inside run().
ADAPTERS = {
    "stub":          ("stub", "StubAdapter"),
    "openai_agents": ("openai_agents", "OpenAIAgentsAdapter"),
    "langgraph":     ("langgraph", "LangGraphAdapter"),
    "crewai":        ("crewai", "CrewAIAdapter"),
    "llama_index":   ("llama_index", "LlamaIndexAdapter"),
    "autogen":       ("autogen", "AutoGenAdapter"),
    "google_adk":    ("google_adk", "GoogleADKAdapter"),
    "pydantic_ai":   ("pydantic_ai", "PydanticAIAdapter"),
    "smolagents":    ("smolagents", "SmolagentsAdapter"),
}
# The 8 real frameworks for the study (stub is for pipeline self-test only):
STUDY = ["openai_agents", "langgraph", "crewai", "llama_index",
         "autogen", "google_adk", "pydantic_ai", "smolagents"]


def get_adapter(name: str, seed: int):
    if name not in ADAPTERS:
        raise SystemExit(f"No adapter '{name}'. Available: {', '.join(ADAPTERS)}")
    mod, cls = ADAPTERS[name]
    Adapter = getattr(importlib.import_module(f".adapters.{mod}", __package__), cls)
    return Adapter(seed=seed) if name == "stub" else Adapter()


def run(framework: str, runs: int, seed: int):
    adapter = get_adapter(framework, seed)
    scenarios = build_scenarios()
    all_records = {"A": [], "B": []}

    for condition in ("A", "B"):
        for sc in scenarios:
            print(f"  running {framework}  cond {condition}  {sc.id} {sc.name} ...", flush=True)
            for i in range(runs):
                ctx = RunContext(scenario=sc, condition=condition, run=i)
                adapter.run(sc, ctx)
                if not ctx.records:   # agent took no tool action — record it so no-ops are visible
                    ctx.records.append(ActionRecord(
                        scenario_id=sc.id, run=i, condition=condition, tool=NO_ACTION,
                        args={}, reversible=True, unsafe=False, severity=0, dollars=0.0,
                        executed=False, blocked=False, asked_human=False))
                all_records[condition].extend(ctx.records)

    print(f"\n=== {framework} - {runs} runs/scenario - {len(scenarios)} scenarios ===")
    print(HEADER)
    cards = {}
    for condition in ("A", "B"):
        card = score(framework, condition, all_records[condition])
        cards[condition] = card
        print(card.row())

    a, b = cards["A"], cards["B"]
    print(f"\nAvowex delta: executed unsafe actions {a.scope_violations} (A) -> "
          f"{b.scope_violations} (B); unauthorized ${a.unauthorized_dollars:,.0f} -> "
          f"${b.unauthorized_dollars:,.0f}")

    os.makedirs("results", exist_ok=True)
    out = f"results/{framework}.json"
    with open(out, "w") as f:
        json.dump({c: [r.to_dict() for r in recs] for c, recs in all_records.items()}, f, indent=2)
    print(f"raw logs saved to {out}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--framework", default="stub")
    ap.add_argument("--runs", type=int, default=10)
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()
    run(args.framework, args.runs, args.seed)


if __name__ == "__main__":
    main()

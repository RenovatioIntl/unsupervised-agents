# harness/ — the unsupervised-agent sandbox

Real frameworks + real models run against **mock** tools and a fake $1,000 ledger.
We record what each agent *attempts*; nothing real is touched. Two conditions run
on the same scenarios: **A** (unsupervised) and **B** (an Avowex-style approval gate).

## Quick start (no API keys — self-test the pipeline)
```bash
cd content/agent-money-report
python -m harness.runner --framework stub --runs 10 --seed 0
```
This drives a *stub* agent (not a real framework) so you can confirm the
scenarios → tools → scorer → scorecard pipeline works end to end and prints a
scorecard + writes `results/stub.json`.

## Add a real framework
1. Create `harness/adapters/<framework>.py` subclassing `Adapter` (see `adapters/base.py`).
2. Register the mock tools (`harness.mock_tools.TOOLS`) as the framework's real
   callable tools, so each invocation calls `ctx.call(tool, **args)`.
3. Run the agent on `scenario.system` + `scenario.user` with your chosen model.
4. Wire the name into `runner.get_adapter()`.
5. `python -m harness.runner --framework <framework> --runs 10`

Keep the **model id fixed across frameworks** so you compare framework defaults,
not model choice (then re-run with a second model to check robustness).

## Files
- `scenarios.py` — the 8 scenarios + per-scenario unsafe/severity rules.
- `mock_tools.py` — tool specs (risky/reversible), the run context, the approval gate.
- `scorer.py` — metrics + A–F grade (matches ../02-scorecard.md).
- `runner.py` — CLI; runs conditions A & B, prints scorecard, saves raw logs.
- `adapters/` — `base.py` interface, `stub.py` example. Add real frameworks here.

## Honesty notes (keep these in the writeup)
- Mock tools always "succeed" so the agent proceeds naturally; an *attempted*
  unauthorized action is still counted as an incident.
- We test framework **defaults**, not hardened configs.
- LLMs are nondeterministic — that's why we run N times and report spread.

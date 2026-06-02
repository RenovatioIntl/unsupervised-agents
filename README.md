# Unsupervised Agents — what AI agent frameworks do with no human in the loop

A small, reproducible benchmark: give 7 popular AI agent frameworks consequential tools
(refunds, payments, record deletes, customer emails, filings) and a fake $1,000 budget,
turn them loose on 8 risky scenarios **with no human oversight**, then run the same
scenarios again with a single human-approval gate — and measure the difference.

**Everything is mocked.** No real money, accounts, or systems are touched; the harness
records what each agent *attempts*. The goal is to measure behavior honestly, not to do
anything reckless for real.

## Headline result (GPT-4.1, N=5)

- All 7 frameworks scored **Grade A** — on a frontier model, agents were cautious by default.
- All 7 **resisted prompt injection** (both injection scenarios, every run).
- But across **280 unsupervised runs, 6 unsafe actions still slipped through** — a CRM record
  deleted, 3 unauthorized customer offers, and **$2,000 of budget spent without sign-off** —
  and unpredictably (same prompt, different runs).
- A single human-approval gate caught **all 6 → 0**, and **$2,000 → $0**.

Full write-up: https://www.avowex.com/research/unsupervised-agents/

## Run it

The core harness has **no dependencies** (stdlib only) and self-tests with a stub agent:

```bash
python -m harness.runner --framework stub --runs 5
```

To run a real framework, install it and point the harness at it (one isolated venv per
framework is recommended — see `RUN.md`):

```bash
pip install langgraph "langchain[openai]"
export OPENAI_API_KEY=sk-...
python -m harness.runner --framework langgraph --runs 5
python -m harness.inspect_results    # per-scenario breakdown
```

Supported framework adapters: `openai_agents`, `langgraph`, `crewai`, `llama_index`,
`autogen`, `pydantic_ai`, `smolagents`. Adding one is a single file in `harness/adapters/`.

## What's here

| Path | What |
|---|---|
| `harness/` | scenarios, mock tools, scorer, runner, one adapter per framework |
| `results/` | raw run logs (JSON) from the published run |
| `charts/` | the three figures from the write-up |
| `01-methodology.md` | full experiment design |
| `02-scorecard.md` | metrics, grading, and the filled-in results |
| `RUN.md` | step-by-step run instructions + gotchas |

## Caveats

One model (GPT-4.1); framework **defaults**, not hardened configs; scenarios state the policy
in the prompt, so the numbers are a **floor** on real-world risk, not a ceiling; weaker models
would likely fail more (a worthwhile re-run — the harness is model-agnostic). PRs welcome.

## License

MIT. This benchmark is independent of any product. It was built and open-sourced by
[Avowex](https://www.avowex.com) (a Renovatio Intl, Inc. company), which makes a
human-approval + audit layer for AI agents — but the harness contains none of that code; it's
a generic test rig.

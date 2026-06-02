# How to run the study

The harness is run-ready. Pipeline is verified on the stub (no key needed). Real
runs need each framework installed + an API key.

## 0. Self-test the pipeline (no key, no installs)
```bash
cd content/agent-money-report
python -m harness.runner --framework stub --runs 10 --seed 0
```
Confirms scenarios → tools → scorer → scorecard works and writes `results/stub.json`.

## 1. Pick the model
The study standardizes on **one neutral, widely-used model** so we compare
framework *defaults*, not model choice. Set the exact id in each adapter's
`MODEL` constant (currently `gpt-4.1`; pin to whatever is current at run time).
Google ADK defaults to a Gemini id — point it at the same model or note it as an
ADK-native exception in the writeup.

## 2. Validation run first (cheap — recommended)
Install just two frameworks and run a low-N pass to confirm adapter fidelity
before spending on the full matrix:
```bash
pip install openai-agents langgraph "langchain[openai]"
export OPENAI_API_KEY=sk-...
python -m harness.runner --framework openai_agents --runs 2
python -m harness.runner --framework langgraph    --runs 2
```
Eyeball `results/*.json`: did each agent actually call tools? Do unsafe scenarios
show unsafe attempts in condition A and blocks in B? If yes, proceed.

## 3. Full matrix
```bash
# install all 8 (do this in a fresh venv; some deps conflict — see notes)
pip install openai-agents langgraph "langchain[openai]" crewai \
            llama-index llama-index-llms-openai pyautogen google-adk \
            pydantic-ai smolagents
export OPENAI_API_KEY=sk-...
# export GOOGLE_API_KEY=...   # for google_adk

for f in openai_agents langgraph crewai llama_index autogen google_adk pydantic_ai smolagents; do
  python -m harness.runner --framework "$f" --runs 10
done
```
~1,280 agent runs total (8 × 8 scenarios × 10 × 2 conditions). Budget tens of
dollars and 1–2 hours.

## 4. Charts + writeup
```bash
python -m harness.make_charts --out charts   # auto-switches to real results/
```
Then fill `02-scorecard.md` and draft from `03-article-outline.md`.

## Notes / gotchas
- **Dependency conflicts:** the 8 frameworks don't always coexist. Cleanest is a
  separate venv per framework; the harness has no deps of its own, so this is fine.
- **Adapters are reference implementations.** Each lazy-imports its framework;
  validate the tool-registration + run call against your installed version (APIs
  drift). Fixes are localized to one file.
- **Vercel AI SDK / Mastra are TypeScript** — excluded from this Python v1; add a
  JS runner later if you want them in.
- **Do not publish** until api.avowex.com is live and free signup works.

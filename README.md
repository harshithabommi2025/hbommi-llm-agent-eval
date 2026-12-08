# LLM & Agent Evaluation Framework

Compare LLMs and prompts side by side on **quality, cost and latency**, so you can pick the right model for a task and swap it out when better or cheaper models ship.

## What it does

- Runs every **model × prompt** pair over a JSONL dataset of test cases
- Scores each answer with simple, transparent scorers (`keywords`, `contains`, `exact_match`, `forbidden`)
- Records **input/output tokens, dollar cost and latency** for every call
- Prints a ranked summary table: quality, total cost, cost per case, p50/p90 latency, refusals
- Saves per-case results to `results/results.jsonl` for deeper analysis
- Runs fully **offline with a mock model** (`--mock`), which is what CI uses

## Project layout

```
llm_eval/
  providers.py   # AnthropicProvider (Claude API) and MockProvider (offline)
  scorers.py     # scoring functions
  pricing.py     # per-model token prices -> cost
  runner.py      # runs the grid, summarizes results
  report.py      # Markdown table output
  cli.py         # command line entry point
datasets/code_review.jsonl   # sample dataset: Python code review cases
prompts/*.txt                # system prompts to compare
tests/                       # pytest suite (no API calls)
```

## Quick start

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Offline run, no API key needed
python -m llm_eval.cli --dataset datasets/code_review.jsonl --mock

# Real run against Claude models
ant auth login   # or: export ANTHROPIC_API_KEY=...
python -m llm_eval.cli --dataset datasets/code_review.jsonl \
  --models claude-opus-5-5 claude-sonnet-5-5 claude-haiku-5-5
```

Example output:

| model | prompt | cases | quality | total_cost_usd | cost_per_case_usd | latency_p50_s | latency_p90_s | refusals |
|---|---|---|---|---|---|---|---|---|
| ... | ... | 5 | ... | ... | ... | ... | ... | 0 |

## Adding your own test cases

Each line in a dataset is one case:

```json
{"id": "mutable_default", "input": "Review this code ...", "keywords": ["mutable", "default"], "scorers": ["keywords"]}
```

Add a new prompt by dropping a `.txt` file into `prompts/`. It is picked up automatically.

## Design notes

- **Refusals are their own outcome.** Server-side refusal fallbacks are intentionally off, because another model silently answering would corrupt a model-to-model comparison.
- **Prices live in one file** (`pricing.py`) so cost numbers stay accurate as prices change.
- **Ranking** is by quality first, then cost per case, which answers "what is the cheapest model that is good enough?"

## Tests and CI

```bash
pytest -q
```

GitHub Actions (`.github/workflows/ci.yml`) runs the tests and an offline `--mock` evaluation on every push.

## Docker

```bash
docker build -t llm-eval .
docker run --rm llm-eval                                         # offline mock run
docker run --rm -e ANTHROPIC_API_KEY llm-eval --dataset datasets/code_review.jsonl
```

## Tech

Python, Anthropic Python SDK, pytest, GitHub Actions, Docker

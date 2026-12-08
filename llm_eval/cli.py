"""Command line entry point.

    python -m llm_eval.cli --dataset datasets/code_review.jsonl --prompts prompts \
        --models claude-opus-5-5 claude-sonnet-5-5 claude-haiku-5-5
"""

from __future__ import annotations

import argparse

from .providers import AnthropicProvider, MockProvider
from .report import to_markdown
from .runner import load_dataset, load_prompts, run, save_results, summarize


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Compare LLMs and prompts by quality, cost and latency.")
    parser.add_argument("--dataset", required=True)
    parser.add_argument("--prompts", default="prompts")
    parser.add_argument("--models", nargs="+", default=["claude-opus-5-5", "claude-sonnet-5-5", "claude-haiku-5-5"])
    parser.add_argument("--out", default="results/results.jsonl")
    parser.add_argument("--mock", action="store_true", help="Run offline with a mock model (no API calls).")
    args = parser.parse_args(argv)

    provider = MockProvider(default="Possible bug: off-by-one in the loop range.") if args.mock else AnthropicProvider()
    models = ["mock-model"] if args.mock else args.models
    results = run(provider, models, load_prompts(args.prompts), load_dataset(args.dataset))
    save_results(results, args.out)
    print(to_markdown(summarize(results)))
    print(f"\nPer-case results saved to {args.out}")


if __name__ == "__main__":
    main()

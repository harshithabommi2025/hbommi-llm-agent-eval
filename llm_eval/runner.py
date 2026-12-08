"""Run every (model, prompt) pair over a dataset and collect results."""

from __future__ import annotations

import json
import statistics
from dataclasses import asdict, dataclass
from pathlib import Path

from .pricing import cost_usd
from .providers import Provider
from .scorers import score


@dataclass
class Result:
    model: str
    prompt: str
    case_id: str
    score: float
    cost_usd: float
    latency_s: float
    input_tokens: int
    output_tokens: int
    stop_reason: str


def load_dataset(path: str | Path) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def load_prompts(folder: str | Path) -> dict[str, str]:
    return {p.stem: p.read_text(encoding="utf-8") for p in sorted(Path(folder).glob("*.txt"))}


def run(provider: Provider, models: list[str], prompts: dict[str, str], cases: list[dict]) -> list[Result]:
    results = []
    for model in models:
        for prompt_name, system in prompts.items():
            for case in cases:
                c = provider.complete(model, system, case["input"])
                results.append(
                    Result(
                        model=model,
                        prompt=prompt_name,
                        case_id=case["id"],
                        score=0.0 if c.stop_reason == "refusal" else score(c.text, case),
                        cost_usd=cost_usd(model, c.input_tokens, c.output_tokens),
                        latency_s=c.latency_s,
                        input_tokens=c.input_tokens,
                        output_tokens=c.output_tokens,
                        stop_reason=c.stop_reason,
                    )
                )
    return results


def summarize(results: list[Result]) -> list[dict]:
    """One row per (model, prompt): mean quality, total cost, median and p90 latency."""
    groups: dict[tuple[str, str], list[Result]] = {}
    for r in results:
        groups.setdefault((r.model, r.prompt), []).append(r)
    rows = []
    for (model, prompt), rs in groups.items():
        lat = sorted(r.latency_s for r in rs)
        p90 = lat[min(len(lat) - 1, int(round(0.9 * (len(lat) - 1))))]
        rows.append(
            {
                "model": model,
                "prompt": prompt,
                "cases": len(rs),
                "quality": round(statistics.mean(r.score for r in rs), 3),
                "total_cost_usd": round(sum(r.cost_usd for r in rs), 6),
                "cost_per_case_usd": round(sum(r.cost_usd for r in rs) / len(rs), 6),
                "latency_p50_s": round(statistics.median(lat), 3),
                "latency_p90_s": round(p90, 3),
                "refusals": sum(r.stop_reason == "refusal" for r in rs),
            }
        )
    return sorted(rows, key=lambda r: (-r["quality"], r["cost_per_case_usd"]))


def save_results(results: list[Result], path: str | Path) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for r in results:
            f.write(json.dumps(asdict(r)) + "\n")

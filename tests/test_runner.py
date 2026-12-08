from llm_eval.pricing import cost_usd
from llm_eval.providers import MockProvider
from llm_eval.report import to_markdown
from llm_eval.runner import load_dataset, load_prompts, run, summarize
from llm_eval.scorers import score


def test_keyword_score_is_fraction_of_hits():
    case = {"keywords": ["mutable", "default"], "scorers": ["keywords"]}
    assert score("The mutable list is shared.", case) == 0.5


def test_cost_uses_price_table():
    assert cost_usd("claude-haiku-5-5", 1_000_000, 0) == 0.10


def test_end_to_end_with_mock_provider():
    cases = load_dataset("datasets/code_review.jsonl")
    prompts = load_prompts("prompts")
    provider = MockProvider(answers={"seen=[]": "Mutable default argument is shared across calls."})
    results = run(provider, ["mock-model"], prompts, cases)
    assert len(results) == len(cases) * len(prompts)
    rows = summarize(results)
    assert rows[0]["cases"] == len(cases)
    assert "quality" in to_markdown(rows)


def test_refusal_scores_zero():
    from llm_eval.providers import Completion

    class Refuser:
        def complete(self, model, system, user):
            return Completion("", 5, 0, 0.01, stop_reason="refusal")

    results = run(Refuser(), ["mock-model"], {"p": "x"}, [{"id": "a", "input": "q", "expected": "", "scorers": ["contains"]}])
    assert results[0].score == 0.0
    assert summarize(results)[0]["refusals"] == 1

"""Scorers turn a model answer into a score between 0 and 1."""

from __future__ import annotations

import re


def exact_match(answer: str, case: dict) -> float:
    return float(answer.strip().lower() == str(case["expected"]).strip().lower())


def contains(answer: str, case: dict) -> float:
    return float(str(case["expected"]).lower() in answer.lower())


def keywords(answer: str, case: dict) -> float:
    """Fraction of required keywords that appear in the answer."""
    words = case.get("keywords", [])
    if not words:
        return 0.0
    hits = sum(1 for w in words if re.search(re.escape(w), answer, re.IGNORECASE))
    return hits / len(words)


def forbidden(answer: str, case: dict) -> float:
    """1.0 when none of the forbidden phrases appear (e.g. hallucinated APIs)."""
    bad = case.get("forbidden", [])
    return float(not any(b.lower() in answer.lower() for b in bad))


SCORERS = {
    "exact_match": exact_match,
    "contains": contains,
    "keywords": keywords,
    "forbidden": forbidden,
}


def score(answer: str, case: dict) -> float:
    """Average of every scorer the case asks for (default: keywords)."""
    names = case.get("scorers", ["keywords"])
    values = [SCORERS[n](answer, case) for n in names]
    return sum(values) / len(values)

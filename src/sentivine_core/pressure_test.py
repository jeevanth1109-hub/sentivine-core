"""Validation for structured adversarial-review outputs."""

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class PressureTest:
    score: int
    verdict: str
    rebuttals: tuple[str, str, str]
    strongest_rebuttal_index: int
    rewrite: str
    why_rewrite_works: str


def _word_count(value: str) -> int:
    return len(value.split())


def validate_pressure_test(payload: Any) -> PressureTest:
    """Validate the response contract used by Sentivine's adversary-review function.

    This validates structure and rubric consistency; it does not judge whether
    the AI-generated criticism is factually correct or genuinely persuasive.
    """
    if not isinstance(payload, dict):
        raise TypeError("payload must be a dictionary.")

    required = {
        "score",
        "verdict",
        "rebuttals",
        "strongestRebuttalIndex",
        "rewrite",
        "whyRewriteWorks",
    }
    missing = required.difference(payload)
    extra = set(payload).difference(required)
    if missing:
        raise ValueError(f"Missing required field(s): {', '.join(sorted(missing))}")
    if extra:
        raise ValueError(f"Unexpected field(s): {', '.join(sorted(extra))}")

    score = payload["score"]
    if isinstance(score, bool) or not isinstance(score, int) or not 0 <= score <= 100:
        raise ValueError("score must be an integer from 0 to 100.")

    expected_verdict = "ship" if score >= 80 else "revise" if score >= 60 else "rewrite"
    if payload["verdict"] != expected_verdict:
        raise ValueError(f"verdict must be {expected_verdict!r} for score {score}.")

    rebuttals = payload["rebuttals"]
    if (
        not isinstance(rebuttals, list)
        or len(rebuttals) != 3
        or any(not isinstance(item, str) or not item.strip() for item in rebuttals)
    ):
        raise ValueError("rebuttals must contain exactly three non-empty strings.")

    strongest = payload["strongestRebuttalIndex"]
    if isinstance(strongest, bool) or not isinstance(strongest, int) or strongest not in (0, 1, 2):
        raise ValueError("strongestRebuttalIndex must be 0, 1, or 2.")

    rewrite = payload["rewrite"]
    explanation = payload["whyRewriteWorks"]
    if not isinstance(rewrite, str) or not rewrite.strip():
        raise ValueError("rewrite must be a non-empty string.")
    if _word_count(rewrite) > 18:
        raise ValueError("rewrite must contain at most 18 words.")
    if not isinstance(explanation, str) or not explanation.strip():
        raise ValueError("whyRewriteWorks must be a non-empty string.")
    if _word_count(explanation) > 25:
        raise ValueError("whyRewriteWorks must contain at most 25 words.")

    return PressureTest(
        score=score,
        verdict=expected_verdict,
        rebuttals=tuple(rebuttals),
        strongest_rebuttal_index=strongest,
        rewrite=rewrite,
        why_rewrite_works=explanation,
    )

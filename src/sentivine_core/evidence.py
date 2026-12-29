"""Transparent heuristic scoring of evidence-source composition."""

from dataclasses import dataclass, field


_WEIGHTS = {
    "sec": 55,
    "manual_pulse": 30,
    "vision": 25,
    "voice": 10,
    "social": 8,
}


@dataclass(frozen=True)
class EvidenceSource:
    kind: str
    label: str = ""
    ticker_kinds: tuple[str, ...] = field(default_factory=tuple)


def evidence_strength(sources: list[EvidenceSource]) -> dict:
    """Calculate a source-composition heuristic on a 0-100 scale.

    This score reflects configured source weights and diversity bonuses only.
    It is not a probability, truth score, or statistically calibrated confidence.
    """
    if not sources:
        return {
            "score": 0,
            "contributions": [],
            "diversity_bonus": 0,
            "macro_bonus": 0,
            "interpretation": "No evidence sources supplied.",
        }

    unknown = sorted({source.kind for source in sources if source.kind not in _WEIGHTS})
    if unknown:
        raise ValueError(f"Unsupported evidence source type(s): {', '.join(unknown)}")

    counts: dict[str, int] = {}
    for source in sources:
        counts[source.kind] = counts.get(source.kind, 0) + 1

    contributions = [
        {"kind": kind, "weight": _WEIGHTS[kind], "count": count}
        for kind, count in counts.items()
    ]
    contributions.sort(key=lambda item: item["weight"], reverse=True)

    diversity_bonus = (5 if len(counts) >= 2 else 0) + (5 if len(counts) >= 3 else 0)
    all_ticker_kinds = {kind for source in sources for kind in source.ticker_kinds}
    macro_bonus = 3 if {"equity", "macro"}.issubset(all_ticker_kinds) else 0
    score = min(100, sum(item["weight"] for item in contributions) + diversity_bonus + macro_bonus)

    return {
        "score": score,
        "contributions": contributions,
        "diversity_bonus": diversity_bonus,
        "macro_bonus": macro_bonus,
        "interpretation": "Heuristic source-composition score; not a probability of truth.",
    }

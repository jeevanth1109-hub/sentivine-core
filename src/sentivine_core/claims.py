"""Heuristic detection of numeric and verifiable-looking claims."""

from dataclasses import dataclass
import re


@dataclass(frozen=True)
class Claim:
    text: str
    kind: str


_PATTERNS = (
    ("percent", re.compile(r"\b\d+(?:\.\d+)?\s?%")),
    ("currency", re.compile(r"(?:[$€£¥₹])\s?\d[\d,]*(?:\.\d+)?(?:[kKmMbB])?")),
    ("magnitude", re.compile(r"\b\d[\d,]*(?:\.\d+)?\s?(?:k|m|bn|b|million|billion|thousand)\b", re.I)),
    ("ratio", re.compile(r"\b\d+(?:\.\d+)?\s?(?:x|×)\b", re.I)),
    ("duration", re.compile(r"\b\d+\s?(?:day|week|month|quarter|qtr|year|yr|hr|hour|min|minute)s?\b", re.I)),
    ("count", re.compile(r"\b\d{2,}(?:[,.]\d+)?\b")),
)


def detect_claims(text: str) -> list[Claim]:
    """Find numeric tokens that may warrant verification.

    This is a heuristic extractor, not a fact-checker. It does not establish
    whether a detected statement is true or false.
    """
    if not isinstance(text, str):
        raise TypeError("text must be a string.")

    found: list[Claim] = []
    seen: set[tuple[str, str]] = set()
    occupied: list[tuple[int, int]] = []

    for kind, pattern in _PATTERNS:
        for match in pattern.finditer(text):
            span = match.span()
            if any(span[0] < end and span[1] > start for start, end in occupied):
                continue
            key = (kind, match.group(0).casefold())
            if key in seen:
                continue
            seen.add(key)
            found.append(Claim(text=match.group(0).strip(), kind=kind))
            occupied.append(span)

    return found


def summarize_claims(claims: list[Claim]) -> str:
    """Return a compact count by claim kind."""
    if not claims:
        return "No numeric claims detected — consider adding a metric."
    counts: dict[str, int] = {}
    for claim in claims:
        counts[claim.kind] = counts.get(claim.kind, 0) + 1
    return " · ".join(f"{count} {kind}" for kind, count in counts.items())

"""Reproducible text perturbations and prediction-consistency evaluation."""

from dataclasses import dataclass
from collections.abc import Callable, Sequence


@dataclass(frozen=True)
class Perturbation:
    name: str
    transform: Callable[[str], str]


def standard_perturbations() -> tuple[Perturbation, ...]:
    """Return a small deterministic set of surface-form transformations."""
    return (
        Perturbation("uppercase", str.upper),
        Perturbation("lowercase", str.lower),
        Perturbation("collapse_whitespace", lambda text: " ".join(text.split())),
        Perturbation("append_period", lambda text: text.rstrip() + "."),
        Perturbation("append_exclamation", lambda text: text.rstrip() + "!"),
    )


def evaluate_consistency(
    text: str,
    predictor: Callable[[str], str],
    perturbations: Sequence[Perturbation] | None = None,
) -> dict:
    """Measure whether a predictor preserves its label under given transforms.

    The predictor is supplied by the caller, keeping model dependencies out of
    the core package. The result measures consistency, not correctness.
    """
    if not isinstance(text, str) or not text.strip():
        raise ValueError("text must be a non-empty string.")
    if not callable(predictor):
        raise TypeError("predictor must be callable.")

    selected = tuple(perturbations if perturbations is not None else standard_perturbations())
    original = predictor(text)
    if not isinstance(original, str) or not original:
        raise ValueError("predictor must return a non-empty string label.")

    results = []
    for perturbation in selected:
        transformed = perturbation.transform(text)
        prediction = predictor(transformed)
        if not isinstance(prediction, str) or not prediction:
            raise ValueError(f"predictor returned an invalid label for {perturbation.name}.")
        results.append({
            "name": perturbation.name,
            "text": transformed,
            "prediction": prediction,
            "consistent": prediction == original,
        })

    consistency = (
        sum(item["consistent"] for item in results) / len(results)
        if results else 1.0
    )
    return {
        "original_prediction": original,
        "consistency": consistency,
        "total_perturbations": len(results),
        "consistent_perturbations": sum(item["consistent"] for item in results),
        "results": results,
    }

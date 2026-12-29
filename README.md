# Sentivine Core

[![Python core](https://github.com/jeevanth1109-hub/sentivine-core/actions/workflows/python-core.yml/badge.svg)](https://github.com/jeevanth1109-hub/sentivine-core/actions/workflows/python-core.yml)
[![Python versions](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/)

A dependency-light Python library of deterministic evaluation utilities informed by the Sentivine application. It provides small, composable building blocks for evaluating labelled predictions, identifying numeric claims for review, describing evidence-source composition, and testing prediction consistency under simple text transformations.

## Project status

**Pre-alpha.** The public API may change before a stable 1.0 release. The library is not a fact-checker, does not establish truth, and does not provide calibrated confidence estimates.

## Features

- **Classification metrics:** accuracy, macro precision/recall/F1, and per-class support and metrics.
- **Claim extraction:** heuristic detection of percentages, currency amounts, magnitudes, ratios, durations, and larger counts.
- **Evidence composition:** transparent source-weight and diversity scoring with an explicit interpretation.
- **Consistency evaluation:** reproducible text perturbations and comparison of caller-supplied prediction labels.
- **Pressure-test contracts:** validation of the structured response format used by Sentivine's adversarial-review workflow.

## Requirements and development install

- Python 3.10 or newer.
- No runtime third-party dependencies.

For a development checkout:

```bash
python -m pip install -e ".[dev]"
python -m pytest -q
```

The package is not yet published to PyPI. Do not use `pip install sentivine-core` until a public package release is announced.

## Quick start

```python
from sentivine_core import classification_metrics, detect_claims, evaluate_consistency

metrics = classification_metrics(
    ["positive", "negative", "positive"],
    ["positive", "positive", "positive"],
)
print(metrics["macro_f1"])

claims = detect_claims("Revenue grew 12.5% and reached $2.4m.")
for claim in claims:
    print(claim.kind, claim.text)

stability = evaluate_consistency(
    "The launch improved retention.",
    predictor=lambda text: "positive",
)
print(stability["consistency"])
```

## API overview

### `classification_metrics(y_true, y_pred)`

Returns a dictionary containing `accuracy`, `macro_precision`, `macro_recall`, `macro_f1`, and `per_class`. Labels are inferred in first-seen order from the true and predicted sequences. Undefined per-class precision or recall is represented as `0.0`.

### `detect_claims(text)` and `summarize_claims(claims)`

Returns immutable `Claim(text, kind)` records for numeric-looking spans. Detection is intentionally heuristic: it identifies statements that may deserve a human or external verification step, not whether those statements are accurate.

### `evidence_strength(sources)`

Accepts `EvidenceSource(kind, label="", ticker_kinds=())` records. Returns a score, source contributions, diversity and macro bonuses, and an interpretation. The score is a configurable source-composition heuristic—not a probability, truth score, or calibrated confidence measure.

### `evaluate_consistency(text, predictor, perturbations=None)`

Runs a caller-supplied prediction function on the original text and on each selected `Perturbation(name, transform)`. Returns the original prediction, consistency fraction, and per-transformation results. The default transformations change case, whitespace, and terminal punctuation. Consistency does not imply correctness.

### `validate_pressure_test(payload)`

Validates the structure and rubric constraints of a pressure-test payload and returns a `PressureTest` record. It requires a score, matching verdict, exactly three rebuttals, a valid strongest-rebuttal index, and bounded rewrite/explanation lengths. It does not assess factuality, safety, or persuasive quality.

## Interpretation and limitations

- Classification metrics require ground-truth labels and can be misleading when the evaluation sample is unrepresentative.
- Claim detection can miss claims or detect irrelevant numeric text. It is not fact-checking.
- Evidence-source scores reflect configured weights and diversity bonuses only. They are not empirically calibrated.
- Perturbation consistency covers only the transformations supplied; it does not establish correctness or robustness to all real-world inputs.
- Pressure-test validation checks a data contract, not the quality or truth of generated content.
- This package does not make investment, medical, legal, or other high-stakes decisions.

## Contributing and security

See [CONTRIBUTING.md](CONTRIBUTING.md) for development and pull-request guidance. See [SECURITY.md](SECURITY.md) for vulnerability reporting.

## Licence

The contents of this standalone repository are licensed under the MIT License. See [LICENSE](LICENSE). This licence does not automatically apply to the separate Sentivine application or third-party assets outside this repository.

# Sentivine Core

[![Python core](https://github.com/jeevanth1109-hub/sentivine-core/actions/workflows/python-core.yml/badge.svg)](https://github.com/jeevanth1109-hub/sentivine-core/actions/workflows/python-core.yml)

A dependency-light Python library for deterministic evaluation utilities informed by the Sentivine application.

## Features
- Classification metrics for labelled predictions.
- Heuristic detection of numeric and potentially verifiable claims.
- Transparent evidence-source composition scoring.
- Reproducible text perturbations and prediction-consistency measurement.
- Structural validation for adversarial-review response payloads.

## Status
Pre-alpha. APIs may change. This package does not make factuality, truth, or calibrated-probability guarantees.

## Install and test
```bash
python -m pip install -e ".[dev]"
python -m pytest -q
```

## Quick start
```python
from sentivine_core import classification_metrics
report = classification_metrics(["positive", "negative"], ["positive", "positive"])
print(report["macro_f1"])
```

## Interpretation and limitations
- Classification metrics require ground-truth labels.
- Claim detection is heuristic; it does not fact-check.
- The evidence-source score reflects configured source weights and diversity bonuses. It is not a probability or truth score.
- Perturbation consistency measures output stability under specified transformations. Consistency alone does not establish correctness or robustness against all real-world inputs.
- Pressure-test validation checks structure and rubric constraints; it does not verify factual accuracy, safety, or persuasive quality.

## Contributing
See [CONTRIBUTING.md](CONTRIBUTING.md).

## Licence
The contents of this standalone repository are licensed under the MIT License. See [LICENSE](LICENSE). This licence does not automatically apply to the separate Sentivine application or third-party assets outside this repository.

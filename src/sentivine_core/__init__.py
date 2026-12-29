"""Sentivine Core: deterministic evaluation utilities."""

from .claims import Claim, detect_claims, summarize_claims
from .evidence import EvidenceSource, evidence_strength
from .metrics import classification_metrics
from .pressure_test import PressureTest, validate_pressure_test
from .robustness import Perturbation, evaluate_consistency, standard_perturbations

__all__ = [
    "Claim",
    "EvidenceSource",
    "Perturbation",
    "PressureTest",
    "classification_metrics",
    "detect_claims",
    "evaluate_consistency",
    "evidence_strength",
    "standard_perturbations",
    "validate_pressure_test",
    "summarize_claims",
]

__version__ = "0.1.0"

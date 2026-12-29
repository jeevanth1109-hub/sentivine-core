"""Classification metrics for labelled predictions."""

from collections import Counter
from typing import Sequence


def classification_metrics(
    y_true: Sequence[str],
    y_pred: Sequence[str],
) -> dict:
    """Return accuracy, macro precision/recall/F1 and per-class metrics.

    Labels are inferred in first-seen order from truth and predictions.
    Undefined precision or recall is represented as 0.0 (zero-division=0).
    """
    truth = list(y_true)
    predicted = list(y_pred)

    if not truth or not predicted:
        raise ValueError("y_true and y_pred must not be empty.")
    if len(truth) != len(predicted):
        raise ValueError("y_true and y_pred must have equal lengths.")
    if any(not isinstance(label, str) or not label.strip() for label in truth + predicted):
        raise ValueError("All labels must be non-empty strings.")

    labels = list(dict.fromkeys(truth + predicted))
    per_class = {}

    for label in labels:
        tp = sum(actual == label and guess == label for actual, guess in zip(truth, predicted))
        fp = sum(actual != label and guess == label for actual, guess in zip(truth, predicted))
        fn = sum(actual == label and guess != label for actual, guess in zip(truth, predicted))

        precision = tp / (tp + fp) if tp + fp else 0.0
        recall = tp / (tp + fn) if tp + fn else 0.0
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0

        per_class[label] = {
            "support": sum(actual == label for actual in truth),
            "precision": precision,
            "recall": recall,
            "f1": f1,
        }

    accuracy = sum(a == p for a, p in zip(truth, predicted)) / len(truth)
    return {
        "accuracy": accuracy,
        "macro_precision": sum(item["precision"] for item in per_class.values()) / len(labels),
        "macro_recall": sum(item["recall"] for item in per_class.values()) / len(labels),
        "macro_f1": sum(item["f1"] for item in per_class.values()) / len(labels),
        "per_class": per_class,
    }

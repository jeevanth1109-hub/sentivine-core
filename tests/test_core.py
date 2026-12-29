import pytest

from sentivine_core import (
    EvidenceSource,
    classification_metrics,
    detect_claims,
    evaluate_consistency,
    evidence_strength,
)


def test_classification_metrics_perfect():
    result = classification_metrics(["pos", "neg"], ["pos", "neg"])
    assert result["accuracy"] == 1.0
    assert result["macro_f1"] == 1.0


def test_classification_metrics_rejects_mismatched_lengths():
    with pytest.raises(ValueError):
        classification_metrics(["pos"], ["pos", "neg"])


def test_claim_detection_finds_percent_and_currency():
    claims = detect_claims("Revenue grew 12.5% and reached $2.4m.")
    assert {claim.kind for claim in claims} == {"percent", "currency"}


def test_evidence_strength_is_explicitly_heuristic():
    result = evidence_strength([
        EvidenceSource("sec", ticker_kinds=("equity",)),
        EvidenceSource("manual_pulse", ticker_kinds=("macro",)),
    ])
    assert result["score"] == 93
    assert "not a probability" in result["interpretation"]


def test_consistency_evaluator():
    result = evaluate_consistency(
        "Great product",
        lambda text: "positive",
    )
    assert result["consistency"] == 1.0
    assert result["total_perturbations"] == 5


def test_claim_detection_does_not_double_count_currency_magnitude():
    claims = detect_claims("Revenue reached $2.4m.")
    assert [(claim.text, claim.kind) for claim in claims] == [("$2.4m", "currency")]


def test_claim_detection_returns_empty_for_plain_text():
    assert detect_claims("A thoughtful product update.") == []


def test_evidence_strength_caps_at_one_hundred():
    result = evidence_strength([
        EvidenceSource("sec", ticker_kinds=("equity", "macro")),
        EvidenceSource("manual_pulse"),
        EvidenceSource("vision"),
        EvidenceSource("voice"),
        EvidenceSource("social"),
    ])
    assert result["score"] == 100


def test_evidence_strength_rejects_unknown_sources():
    with pytest.raises(ValueError):
        evidence_strength([EvidenceSource("unknown")])


def test_consistency_evaluator_detects_changed_prediction():
    result = evaluate_consistency(
        "A useful product",
        lambda text: "negative" if text.endswith("!") else "positive",
    )
    assert result["consistency"] < 1.0
    assert any(not item["consistent"] for item in result["results"])


def test_consistency_evaluator_supports_no_perturbations():
    result = evaluate_consistency("Text", lambda _: "neutral", [])
    assert result["consistency"] == 1.0
    assert result["total_perturbations"] == 0


def test_claim_detector_rejects_non_string_input():
    with pytest.raises(TypeError):
        detect_claims(None)


def _valid_pressure_test():
    return {
        "score": 84,
        "verdict": "ship",
        "rebuttals": ["Where is the comparison base?", "What changed in the market?", "Can the result be repeated?"],
        "strongestRebuttalIndex": 0,
        "rewrite": "Growth accelerated against a disclosed baseline.",
        "whyRewriteWorks": "It makes the comparison basis explicit.",
    }


def test_pressure_test_validator_accepts_valid_contract():
    from sentivine_core import validate_pressure_test

    result = validate_pressure_test(_valid_pressure_test())
    assert result.score == 84
    assert result.verdict == "ship"
    assert result.strongest_rebuttal_index == 0


def test_pressure_test_validator_rejects_inconsistent_verdict():
    from sentivine_core import validate_pressure_test

    payload = _valid_pressure_test()
    payload["verdict"] = "revise"
    with pytest.raises(ValueError):
        validate_pressure_test(payload)


def test_pressure_test_validator_rejects_wrong_rebuttal_count():
    from sentivine_core import validate_pressure_test

    payload = _valid_pressure_test()
    payload["rebuttals"] = ["Only one"]
    with pytest.raises(ValueError):
        validate_pressure_test(payload)


def test_pressure_test_validator_enforces_rewrite_word_limit():
    from sentivine_core import validate_pressure_test

    payload = _valid_pressure_test()
    payload["rewrite"] = " ".join(["word"] * 19)
    with pytest.raises(ValueError):
        validate_pressure_test(payload)


def test_pressure_test_validator_rejects_out_of_range_index():
    from sentivine_core import validate_pressure_test

    payload = _valid_pressure_test()
    payload["strongestRebuttalIndex"] = 3
    with pytest.raises(ValueError):
        validate_pressure_test(payload)

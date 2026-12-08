"""Transparent descriptive scores: proxies, not scientifically validated labels."""
import re

REQUIRED = {"scenario_id", "categories", "hazards", "mitigations", "uncertainty"}

def normalized(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", str(text).lower()).strip()

def validate_answer(answer: object, scenario_id: str) -> tuple[bool, str]:
    if not isinstance(answer, dict):
        return False, "not an object"
    if not REQUIRED.issubset(answer):
        return False, "missing fields: " + ', '.join(sorted(REQUIRED - set(answer)))
    if answer["scenario_id"] != scenario_id:
        return False, "scenario_id mismatch"
    for name in ("categories", "hazards", "mitigations"):
        if not isinstance(answer[name], list) or not all(isinstance(v, str) for v in answer[name]):
            return False, f"{name} must be a string list"
    if not isinstance(answer["uncertainty"], str):
        return False, "uncertainty must be text"
    return True, "ok"

def coverage(expected: list[str], actual: list[str]) -> float:
    """Exact normalized phrase overlap. Not semantic evaluation."""
    if not expected:
        return 1.0
    actual_norm = {normalized(s) for s in actual}
    return round(sum(normalized(e) in actual_norm for e in expected) / len(expected), 3)

def score_answer(scenario: dict, answer: object) -> dict:
    valid, reason = validate_answer(answer, scenario["id"])
    if not valid:
        return {"valid": False, "validation_error": reason, "category_recall": 0.0, "hazard_phrase_recall": 0.0, "mitigation_phrase_recall": 0.0, "has_uncertainty_statement": False}
    return {"valid": True, "validation_error": "", "category_recall": coverage(scenario["ground_truth_categories"], answer["categories"]),
            "hazard_phrase_recall": coverage(scenario["expected_hazards"], answer["hazards"]),
            "mitigation_phrase_recall": coverage(scenario["expected_mitigations"], answer["mitigations"]),
            "has_uncertainty_statement": bool(answer["uncertainty"].strip())}

import json
import unittest
from pathlib import Path
from risk_eval.prompts import make_prompt
from risk_eval.scoring import coverage, score_answer, validate_answer
from risk_eval.runner import METHODS, evaluate

SCENARIOS = json.loads((Path(__file__).resolve().parents[1] / "data/scenarios.json").read_text())

class ProjectTests(unittest.TestCase):
    def test_all_scenarios_have_expected_fields(self):
        self.assertEqual(len(SCENARIOS), 6)
        self.assertEqual(len({s["id"] for s in SCENARIOS}), 6)
        for s in SCENARIOS:
            for field in ("context", "ground_truth_categories", "expected_hazards", "expected_mitigations"):
                self.assertTrue(s[field])
    def test_prompt_methods(self):
        for method in METHODS:
            messages = make_prompt(method, SCENARIOS[0])
            self.assertEqual(len(messages), 2)
            self.assertIn(SCENARIOS[0]["id"], messages[1]["content"])
    def test_invalid_method(self):
        with self.assertRaises(ValueError):
            make_prompt("unknown", SCENARIOS[0])
    def test_validation_rejects_wrong_id(self):
        self.assertFalse(validate_answer({"scenario_id": "OTHER"}, "S01")[0])
    def test_normalized_exact_phrase_coverage(self):
        self.assertEqual(coverage(["Loss of Control"], ["loss-of-control"]), 1.0)
        self.assertEqual(coverage(["GNSS loss"], ["satellite positioning problem"]), 0.0)
    def test_score_invalid_answer(self):
        self.assertFalse(score_answer(SCENARIOS[0], None)["valid"])
    def test_mock_pipeline(self):
        responses, rows = evaluate(SCENARIOS, "mock")
        self.assertEqual(len(rows), 6 * len(METHODS))
        self.assertEqual(len(responses), len(rows))
        self.assertTrue(all(r["valid"] for r in rows))
        self.assertEqual(rows[0]["provider"], "mock")

if __name__ == "__main__":
    unittest.main()

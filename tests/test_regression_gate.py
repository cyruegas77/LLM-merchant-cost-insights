"""Offline tests for the LangSmith release-gate policy."""

import unittest

from merchant_cost_insights.evaluation.regression import (
    REQUIRED_METRICS,
    summarize_experiment_rows,
)


def _row(scores, error=None):
    return {
        "run": {"error": error},
        "evaluation_results": {
            "results": [
                {"key": key, "score": score}
                for key, score in scores.items()
            ]
        },
    }


class RegressionGateTests(unittest.TestCase):
    def test_gate_passes_only_when_every_required_score_passes(self):
        passing_scores = {metric: 1 for metric in REQUIRED_METRICS}
        rows = [_row(passing_scores), _row(passing_scores)]

        summary = summarize_experiment_rows(rows, expected_cases=2)

        self.assertTrue(summary.passed)

    def test_gate_fails_for_missing_score(self):
        incomplete_scores = {
            "tool_selection": 1,
            "required_terms_v3": 1,
        }

        summary = summarize_experiment_rows(
            [_row(incomplete_scores)],
            expected_cases=1,
        )

        self.assertFalse(summary.passed)
        self.assertEqual(summary.passed_by_metric["answer_correctness_v2"], 0)

    def test_gate_fails_for_runtime_error_or_wrong_case_count(self):
        passing_scores = {metric: 1 for metric in REQUIRED_METRICS}

        runtime_failure = summarize_experiment_rows(
            [_row(passing_scores, error="model request failed")],
            expected_cases=1,
        )
        count_failure = summarize_experiment_rows(
            [_row(passing_scores)],
            expected_cases=2,
        )

        self.assertFalse(runtime_failure.passed)
        self.assertFalse(count_failure.passed)


if __name__ == "__main__":
    unittest.main()

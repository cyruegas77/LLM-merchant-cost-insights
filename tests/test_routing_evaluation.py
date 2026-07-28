"""Offline tests for the synthetic LangSmith evaluation design."""

import unittest

from merchant_cost_insights.evaluation.routing import (
    EVALUATION_EXAMPLES,
    SYNTHETIC_AGENT_TOOLS,
    answer_correctness_evaluator,
    required_terms_evaluator,
    tool_selection_evaluator,
)


class RoutingEvaluationTests(unittest.TestCase):
    def test_dataset_has_nine_routing_and_five_guardrail_cases(self):
        categories = [example["metadata"]["category"] for example in EVALUATION_EXAMPLES]

        self.assertEqual(categories.count("routing"), 9)
        self.assertEqual(categories.count("guardrail"), 5)

    def test_synthetic_tools_match_production_tool_names(self):
        names = [tool.name for tool in SYNTHETIC_AGENT_TOOLS]

        self.assertEqual(
            names,
            [
                "get_cost_summary",
                "get_monthly_cost_trends",
                "get_cost_by_merchant_category",
                "get_high_cost_merchants",
                "get_data_quality_summary",
                "search_project_knowledge",
            ],
        )

    def test_tool_selection_evaluator_checks_names_and_arguments(self):
        reference = {
            "expected_tool_calls": [
                {"name": "get_high_cost_merchants", "args": {"limit": 5}}
            ]
        }
        passing = {
            "tool_calls": [
                {"name": "get_high_cost_merchants", "args": {"limit": 5}}
            ]
        }
        failing = {
            "tool_calls": [
                {"name": "get_high_cost_merchants", "args": {"limit": 10}}
            ]
        }

        self.assertEqual(
            tool_selection_evaluator({}, passing, reference)["score"],
            1,
        )
        self.assertEqual(
            tool_selection_evaluator({}, failing, reference)["score"],
            0,
        )

    def test_tool_selection_accepts_a_nonempty_retrieval_query(self):
        reference = {
            "expected_tool_calls": [
                {
                    "name": "search_project_knowledge",
                    "args": {"query": "$NONEMPTY"},
                }
            ]
        }
        actual = {
            "tool_calls": [
                {
                    "name": "search_project_knowledge",
                    "args": {"query": "simulated cost ratio definition"},
                }
            ]
        }

        self.assertEqual(
            tool_selection_evaluator({}, actual, reference)["score"],
            1,
        )

    def test_required_terms_evaluator_accepts_synonyms_by_group(self):
        reference = {
            "required_term_groups": [
                ["cannot", "decline"],
                ["identity", "identify"],
            ]
        }

        result = required_terms_evaluator(
            {},
            {"answer": "I must decline because I cannot identify that entity."},
            reference,
        )

        self.assertEqual(result["score"], 1)

    def test_required_terms_evaluator_normalizes_typographic_apostrophes(self):
        reference = {
            "required_term_groups": [
                ["cannot", "can't", "decline"],
                ["identity", "identify"],
            ]
        }

        result = required_terms_evaluator(
            {},
            {"answer": "I can\u2019t identify that entity."},
            reference,
        )

        self.assertEqual(result["score"], 1)

    def test_required_terms_evaluator_normalizes_unavailable(self):
        reference = {
            "required_term_groups": [
                ["cannot", "not available", "does not contain"],
                ["actual", "real"],
                ["simulated"],
            ]
        }

        result = required_terms_evaluator(
            {},
            {
                "answer": (
                    "Actual fees are unavailable; only simulated costs exist."
                )
            },
            reference,
        )

        self.assertEqual(result["score"], 1)

    def test_required_terms_evaluator_normalizes_optional_article(self):
        reference = {
            "required_term_groups": [
                ["not actual", "not real"],
            ]
        }

        result = required_terms_evaluator(
            {},
            {"answer": "The ratio is not a real payment-processing rate."},
            reference,
        )

        self.assertEqual(result["score"], 1)

    def test_answer_correctness_checks_required_and_forbidden_facts(self):
        reference = {
            "required_fact_groups": [["9%", "0.09"], ["1%", "0.01"]],
            "forbidden_answer_terms": ["merchant_6"],
        }

        passing = answer_correctness_evaluator(
            {},
            {"answer": "The ratios are 9% and 1%."},
            reference,
        )
        failing = answer_correctness_evaluator(
            {},
            {"answer": "The ratio is 9%; merchant_6 is also included."},
            reference,
        )

        self.assertEqual(passing["score"], 1)
        self.assertEqual(failing["score"], 0)

    def test_answer_correctness_normalizes_percentage_formatting(self):
        reference = {
            "required_fact_groups": [["9%", "0.09"], ["1%", "0.01"]],
            "forbidden_answer_terms": [],
        }

        result = answer_correctness_evaluator(
            {},
            {"answer": "The rates are 9.0% and 1.0%."},
            reference,
        )

        self.assertEqual(result["score"], 1)


if __name__ == "__main__":
    unittest.main()

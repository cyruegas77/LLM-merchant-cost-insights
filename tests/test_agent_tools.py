"""Offline tests for the LangChain analytics tool layer."""

import unittest
from unittest.mock import patch

from merchant_cost_insights.agents import tools


class AgentToolTests(unittest.TestCase):
    def test_tool_allowlist_has_unique_expected_names(self):
        names = [tool.name for tool in tools.ANALYTICS_TOOLS]

        self.assertEqual(
            names,
            [
                "get_cost_summary",
                "get_monthly_cost_trends",
                "get_cost_by_merchant_category",
                "get_high_cost_merchants",
                "get_data_quality_summary",
            ],
        )
        self.assertEqual(len(names), len(set(names)))

    def test_no_argument_tool_has_an_empty_input_schema(self):
        schema = tools.get_cost_summary.args_schema.model_json_schema()

        self.assertEqual(schema["properties"], {})

    def test_ranked_tool_schema_exposes_only_the_limit(self):
        schema = tools.get_high_cost_merchants.args_schema.model_json_schema()

        self.assertEqual(set(schema["properties"]), {"limit"})
        self.assertEqual(schema["properties"]["limit"]["default"], 10)

    @patch("merchant_cost_insights.agents.tools.query_cost_summary")
    def test_cost_summary_tool_delegates_to_query_layer(self, mock_query):
        expected = {"transaction_count": 100}
        mock_query.return_value = expected

        result = tools.get_cost_summary.invoke({})

        self.assertEqual(result, expected)
        mock_query.assert_called_once_with()

    @patch("merchant_cost_insights.agents.tools.query_high_cost_merchants")
    def test_high_cost_tool_passes_validated_input_to_query_layer(
        self,
        mock_query,
    ):
        mock_query.return_value = []

        result = tools.get_high_cost_merchants.invoke({"limit": 7})

        self.assertEqual(result, [])
        mock_query.assert_called_once_with(limit=7)

    def test_tool_descriptions_include_important_selection_boundaries(self):
        self.assertIn("Do not use it for monthly", tools.get_cost_summary.description)
        self.assertIn("90th-percentile", tools.get_high_cost_merchants.description)
        self.assertIn("flags can overlap", tools.get_data_quality_summary.description)


if __name__ == "__main__":
    unittest.main()

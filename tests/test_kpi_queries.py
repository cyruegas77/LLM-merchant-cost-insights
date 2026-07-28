"""Offline tests for the approved KPI query functions."""

import unittest
from unittest.mock import patch

from merchant_cost_insights.analytics import kpi_queries


class KpiQueryTests(unittest.TestCase):
    @patch("merchant_cost_insights.analytics.kpi_queries.run_query")
    def test_cost_summary_returns_its_only_row(self, mock_run_query):
        expected = {"transaction_count": 100, "simulated_cost_ratio": 0.03}
        mock_run_query.return_value = [expected]

        result = kpi_queries.get_cost_summary()

        self.assertEqual(result, expected)
        query = mock_run_query.call_args.args[0]
        self.assertIn("VW_COST_SUMMARY", query)

    @patch("merchant_cost_insights.analytics.kpi_queries.run_query")
    def test_cost_summary_rejects_an_unexpected_grain(self, mock_run_query):
        mock_run_query.return_value = []

        with self.assertRaisesRegex(RuntimeError, "exactly one row"):
            kpi_queries.get_cost_summary()

    @patch("merchant_cost_insights.analytics.kpi_queries.run_query")
    def test_monthly_trends_use_chronological_order(self, mock_run_query):
        mock_run_query.return_value = []

        result = kpi_queries.get_monthly_cost_trends()

        self.assertEqual(result, [])
        query = mock_run_query.call_args.args[0]
        self.assertIn("VW_MONTHLY_COST_TRENDS", query)
        self.assertIn("ORDER BY MONTH_START_DATE, SOURCE_TYPE", query)

    @patch("merchant_cost_insights.analytics.kpi_queries.run_query")
    def test_category_limit_is_bound_as_a_parameter(self, mock_run_query):
        mock_run_query.return_value = []

        kpi_queries.get_cost_by_merchant_category(limit=7)

        query, parameters = mock_run_query.call_args.args
        self.assertIn("VW_COST_BY_MERCHANT_CATEGORY", query)
        self.assertIn("LIMIT %s", query)
        self.assertEqual(parameters, (7,))

    @patch("merchant_cost_insights.analytics.kpi_queries.run_query")
    def test_high_cost_limit_is_bound_as_a_parameter(self, mock_run_query):
        mock_run_query.return_value = []

        kpi_queries.get_high_cost_merchants(limit=5)

        query, parameters = mock_run_query.call_args.args
        self.assertIn("VW_HIGH_COST_MERCHANTS", query)
        self.assertEqual(parameters, (5,))

    def test_ranked_queries_reject_unsafe_limits(self):
        invalid_limits = (0, 101, -1, 1.5, "10", True)

        for invalid_limit in invalid_limits:
            with self.subTest(limit=invalid_limit):
                with self.assertRaises((TypeError, ValueError)):
                    kpi_queries.get_high_cost_merchants(invalid_limit)

    @patch("merchant_cost_insights.analytics.kpi_queries.run_query")
    def test_data_quality_summary_returns_its_only_row(self, mock_run_query):
        expected = {"fact_transaction_rows": 100, "missing_merchant_rows": 2}
        mock_run_query.return_value = [expected]

        result = kpi_queries.get_data_quality_summary()

        self.assertEqual(result, expected)
        query = mock_run_query.call_args.args[0]
        self.assertIn("VW_DATA_QUALITY_SUMMARY", query)


if __name__ == "__main__":
    unittest.main()

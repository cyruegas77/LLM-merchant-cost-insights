"""Offline tests for the shared read-only query runner."""

import unittest
from unittest.mock import MagicMock, patch

from merchant_cost_insights.analytics.query_runner import run_query


class QueryRunnerTests(unittest.TestCase):
    @patch(
        "merchant_cost_insights.analytics.query_runner.get_snowflake_connection"
    )
    def test_run_query_converts_rows_to_lowercase_keyed_dictionaries(
        self,
        mock_get_connection,
    ):
        cursor = MagicMock()
        cursor.description = [("TRANSACTION_COUNT",), ("TOTAL_SIMULATED_COST",)]
        cursor.fetchall.return_value = [(12, 4.5)]

        connection = MagicMock()
        connection.cursor.return_value = cursor
        mock_get_connection.return_value = connection

        result = run_query("SELECT TRANSACTION_COUNT, TOTAL_SIMULATED_COST FROM X")

        self.assertEqual(
            result,
            [{"transaction_count": 12, "total_simulated_cost": 4.5}],
        )
        cursor.close.assert_called_once()
        connection.close.assert_called_once()

    @patch(
        "merchant_cost_insights.analytics.query_runner.get_snowflake_connection"
    )
    def test_run_query_closes_resources_when_execution_fails(
        self,
        mock_get_connection,
    ):
        cursor = MagicMock()
        cursor.execute.side_effect = RuntimeError("database unavailable")

        connection = MagicMock()
        connection.cursor.return_value = cursor
        mock_get_connection.return_value = connection

        with self.assertRaisesRegex(RuntimeError, "database unavailable"):
            run_query("SELECT 1")

        cursor.close.assert_called_once()
        connection.close.assert_called_once()

    @patch(
        "merchant_cost_insights.analytics.query_runner.get_snowflake_connection"
    )
    def test_run_query_rejects_non_select_before_connecting(
        self,
        mock_get_connection,
    ):
        with self.assertRaisesRegex(ValueError, "only accepts SELECT"):
            run_query("DELETE FROM ELO_CORE.FACT_TRANSACTIONS")

        mock_get_connection.assert_not_called()


if __name__ == "__main__":
    unittest.main()

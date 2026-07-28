"""Shared, read-only Snowflake query execution for the analytics layer."""

from typing import Any, Sequence

from merchant_cost_insights.snowflake.connection import get_snowflake_connection


def run_query(
    query: str,
    parameters: Sequence[Any] | None = None,
) -> list[dict[str, Any]]:
    """Execute a query and return rows as dictionaries with lowercase keys.

    This function owns database mechanics only. It does not know what any KPI
    means; the KPI-specific functions decide which approved SQL to execute.
    """

    # This runner belongs to the read-only analytics layer. Rejecting anything
    # except SELECT adds a second safety boundary beneath the agent/tool layer.
    if not query.lstrip().upper().startswith("SELECT"):
        raise ValueError("The analytics query runner only accepts SELECT statements.")

    connection = get_snowflake_connection(schema="ELO_ANALYTICS")
    cursor = None

    try:
        cursor = connection.cursor()
        cursor.execute(query, parameters or ())

        column_names = [column[0].lower() for column in cursor.description]
        return [dict(zip(column_names, row)) for row in cursor.fetchall()]
    finally:
        if cursor is not None:
            cursor.close()
        connection.close()

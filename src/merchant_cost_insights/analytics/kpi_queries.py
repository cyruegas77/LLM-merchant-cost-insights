"""Approved queries for the merchant-cost analytics views."""

from typing import Any

from merchant_cost_insights.analytics.query_runner import run_query


def _require_one_row(
    rows: list[dict[str, Any]],
    view_name: str,
) -> dict[str, Any]:
    """Enforce the documented one-row grain of a summary view."""

    if len(rows) != 1:
        raise RuntimeError(
            f"{view_name} must return exactly one row; received {len(rows)}."
        )

    return rows[0]


def _validate_limit(limit: int, *, maximum: int = 100) -> None:
    """Reject booleans, non-integers, and values outside the safe row limit."""

    if isinstance(limit, bool) or not isinstance(limit, int):
        raise TypeError("limit must be an integer.")

    if not 1 <= limit <= maximum:
        raise ValueError(f"limit must be between 1 and {maximum}.")


def get_cost_summary() -> dict[str, Any]:
    """Return the single portfolio-level row from the approved summary view.

    Snowflake calculates the KPIs in VW_COST_SUMMARY. This function only
    retrieves the defined fields and enforces the view's expected one-row grain.
    """

    query = """
        SELECT
            TRANSACTION_COUNT,
            DISTINCT_CARD_ID_COUNT,
            DISTINCT_MERCHANT_ID_COUNT,
            TOTAL_AMOUNT_PROXY,
            TOTAL_SIMULATED_COST,
            AVG_SIMULATED_COST_PER_TRANSACTION,
            AUTHORIZED_TRANSACTION_COUNT,
            UNAUTHORIZED_TRANSACTION_COUNT,
            SIMULATED_COST_RATIO,
            MISSING_CARD_ROWS,
            MISSING_MERCHANT_ROWS,
            INVALID_PURCHASE_TS_ROWS,
            INVALID_PURCHASE_AMOUNT_ROWS,
            MIN_PURCHASE_DATE,
            MAX_PURCHASE_DATE
        FROM ELO_ANALYTICS.VW_COST_SUMMARY
    """

    rows = run_query(query)

    return _require_one_row(rows, "VW_COST_SUMMARY")


def get_monthly_cost_trends() -> list[dict[str, Any]]:
    """Return monthly KPI rows in chronological and source-type order."""

    query = """
        SELECT
            YEAR_MONTH,
            MONTH_START_DATE,
            SOURCE_TYPE,
            TRANSACTION_COUNT,
            DISTINCT_CARD_COUNT,
            DISTINCT_MERCHANT_COUNT,
            TOTAL_AMOUNT_PROXY,
            TOTAL_SIMULATED_COST,
            AVG_COST_PER_TRANSACTION,
            SIMULATED_COST_RATIO
        FROM ELO_ANALYTICS.VW_MONTHLY_COST_TRENDS
        ORDER BY MONTH_START_DATE, SOURCE_TYPE
    """

    return run_query(query)


def get_cost_by_merchant_category(
    limit: int = 25,
) -> list[dict[str, Any]]:
    """Return the highest-total-cost merchant category/subsector groups.

    The model may choose the number of rows, but this function validates and
    binds that value. It cannot supply SQL, a table name, or a sort expression.
    """

    _validate_limit(limit)

    query = """
        SELECT
            MERCHANT_CATEGORY_ID,
            SUBSECTOR_ID,
            TRANSACTION_COUNT,
            DISTINCT_MERCHANT_COUNT,
            DISTINCT_CARD_COUNT,
            TOTAL_AMOUNT_PROXY,
            TOTAL_SIMULATED_COST,
            AVG_COST_PER_TRANSACTION,
            SIMULATED_COST_RATIO
        FROM ELO_ANALYTICS.VW_COST_BY_MERCHANT_CATEGORY
        ORDER BY
            TOTAL_SIMULATED_COST DESC,
            MERCHANT_CATEGORY_ID,
            SUBSECTOR_ID
        LIMIT %s
    """

    return run_query(query, (limit,))


def get_high_cost_merchants(
    limit: int = 10,
) -> list[dict[str, Any]]:
    """Return screened high-cost merchant candidates by ratio.

    The view owns candidate eligibility and percentile logic. This function
    only sorts the approved result and applies a validated display limit.
    """

    _validate_limit(limit)

    query = """
        SELECT
            MERCHANT_ID,
            MERCHANT_GROUP_ID,
            MERCHANT_CATEGORY_ID,
            SUBSECTOR_ID,
            CITY_ID,
            STATE_ID,
            CATEGORY_1,
            CATEGORY_2,
            CATEGORY_4,
            MOST_RECENT_SALES_RANGE,
            MOST_RECENT_PURCHASES_RANGE,
            TRANSACTION_COUNT,
            DISTINCT_CARD_COUNT,
            TOTAL_AMOUNT_PROXY,
            TOTAL_SIMULATED_COST,
            AVG_SIMULATED_COST_PER_TRANSACTION,
            SIMULATED_COST_RATIO,
            FIRST_TRANSACTION_DATE,
            LAST_TRANSACTION_DATE
        FROM ELO_ANALYTICS.VW_HIGH_COST_MERCHANTS
        ORDER BY
            SIMULATED_COST_RATIO DESC,
            TOTAL_SIMULATED_COST DESC,
            MERCHANT_ID
        LIMIT %s
    """

    return run_query(query, (limit,))


def get_data_quality_summary() -> dict[str, Any]:
    """Return the single portfolio-level data-quality summary row."""

    query = """
        SELECT
            FACT_TRANSACTION_ROWS,
            MISSING_CARD_ROWS,
            MISSING_MERCHANT_ROWS,
            INVALID_PURCHASE_TS_ROWS,
            INVALID_PURCHASE_AMOUNT_ROWS,
            MISSING_MERCHANT_ROW_RATE,
            MIN_PURCHASE_DATE,
            MAX_PURCHASE_DATE
        FROM ELO_ANALYTICS.VW_DATA_QUALITY_SUMMARY
    """

    rows = run_query(query)
    return _require_one_row(rows, "VW_DATA_QUALITY_SUMMARY")

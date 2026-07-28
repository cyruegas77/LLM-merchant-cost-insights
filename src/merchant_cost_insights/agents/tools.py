"""LangChain tools that expose the approved analytics query functions."""

from typing import Any

from langchain.tools import BaseTool, tool

from merchant_cost_insights.analytics.kpi_queries import (
    get_cost_by_merchant_category as query_cost_by_merchant_category,
)
from merchant_cost_insights.analytics.kpi_queries import (
    get_cost_summary as query_cost_summary,
)
from merchant_cost_insights.analytics.kpi_queries import (
    get_data_quality_summary as query_data_quality_summary,
)
from merchant_cost_insights.analytics.kpi_queries import (
    get_high_cost_merchants as query_high_cost_merchants,
)
from merchant_cost_insights.analytics.kpi_queries import (
    get_monthly_cost_trends as query_monthly_cost_trends,
)


@tool
def get_cost_summary() -> dict[str, Any]:
    """Get overall portfolio KPIs and date coverage.

    Use this for questions about total transaction volume, distinct cards or
    merchants, authorization counts, total amount proxy, total or average
    simulated cost, overall simulated cost ratio, or top-level quality counts.
    Do not use it for monthly, merchant, or merchant-category comparisons.
    Amount proxy and simulated costs are analytical units, not real currency.
    """

    return query_cost_summary()


@tool
def get_monthly_cost_trends() -> list[dict[str, Any]]:
    """Get monthly cost and transaction trends separated by source type.

    Use this for time-trend questions, month-over-month comparisons, date
    patterns, or comparisons between historical and new-merchant transaction
    sources. Do not use it for an overall one-row summary or merchant ranking.
    Amount proxy and simulated costs are analytical units, not real currency.
    """

    return query_monthly_cost_trends()


@tool
def get_cost_by_merchant_category(
    limit: int = 25,
) -> list[dict[str, Any]]:
    """Get merchant category and subsector groups ranked by simulated cost.

    Use this to compare category/subsector groups or identify groups with the
    highest total simulated cost. The result is ordered by total simulated cost.
    `limit` is the number of groups to return and must be from 1 through 100.
    Category and subsector IDs are anonymized and must not be assigned invented
    real-world labels. Simulated costs are not actual merchant fees.
    """

    return query_cost_by_merchant_category(limit=limit)


@tool
def get_high_cost_merchants(
    limit: int = 10,
) -> list[dict[str, Any]]:
    """Get merchants that meet the approved high-cost screening definition.

    Use this only for requests about high-cost merchant candidates or merchants
    with unusually high simulated cost ratios. The Snowflake view applies the
    minimum-volume rules and 90th-percentile screening rule. `limit` is the
    number of merchants to return and must be from 1 through 100. A returned
    merchant is a review candidate, not proof of excessive real fees or poor
    performance.
    """

    return query_high_cost_merchants(limit=limit)


@tool
def get_data_quality_summary() -> dict[str, Any]:
    """Get portfolio-level data-quality counts, rate, and date coverage.

    Use this for questions about missing card or merchant IDs, invalid purchase
    timestamps, invalid purchase amounts, missing-merchant rate, or whether data
    quality limits an analysis. Quality flags can overlap, so their counts must
    not be added together as a distinct count of affected rows.
    """

    return query_data_quality_summary()


# This allowlist is the exact set of database capabilities available to the
# first agent. The generic query runner is intentionally not included.
ANALYTICS_TOOLS: list[BaseTool] = [
    get_cost_summary,
    get_monthly_cost_trends,
    get_cost_by_merchant_category,
    get_high_cost_merchants,
    get_data_quality_summary,
]

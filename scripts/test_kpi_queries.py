"""Manual Snowflake smoke test for the approved KPI query functions."""

from merchant_cost_insights.analytics.kpi_queries import (
    get_cost_by_merchant_category,
    get_cost_summary,
    get_data_quality_summary,
    get_high_cost_merchants,
    get_monthly_cost_trends,
)


def main() -> None:
    summary = get_cost_summary()
    monthly_rows = get_monthly_cost_trends()
    category_rows = get_cost_by_merchant_category(limit=5)
    high_cost_rows = get_high_cost_merchants(limit=5)
    quality = get_data_quality_summary()

    print("All approved KPI queries succeeded.")
    print(f"Returned fields: {', '.join(summary.keys())}")
    print(f"Transaction count: {summary['transaction_count']}")
    print(f"Simulated cost ratio: {summary['simulated_cost_ratio']}")
    print(f"Monthly trend rows: {len(monthly_rows)}")
    print(f"Merchant category rows requested/returned: 5/{len(category_rows)}")
    print(f"High-cost merchant rows requested/returned: 5/{len(high_cost_rows)}")
    print(f"Data-quality fact rows: {quality['fact_transaction_rows']}")
    print(
        "Reminder: this ratio uses simulated cost units and normalized "
        "amount-proxy units; it is not a real processing fee rate."
    )


if __name__ == "__main__":
    main()

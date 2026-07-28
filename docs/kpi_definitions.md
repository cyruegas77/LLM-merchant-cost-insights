# KPI Definitions

## Purpose and scope

This document is the business and calculation contract for metrics exposed from
`MERCHANT_ANALYTICS_DB.ELO_ANALYTICS`. Snowflake computes the metrics; dashboards
and agents must read the approved views rather than recalculate metrics from raw
rows.

The source is the anonymized Elo Merchant Category Recommendation dataset. The
dataset's purchase amount is a normalized feature, not a monetary transaction
amount. Therefore, all metrics containing **amount proxy**, **simulated fee**, or
**simulated cost** are analytical demonstrations only.

## Mandatory interpretation rules

- Do not describe `AMOUNT_PROXY` as revenue, sales, spend, GMV, dollars, or any
  other currency measure.
- Do not describe simulated costs as actual fees, processor rates, invoices,
  savings, losses, or financial impact.
- Ratios are unitless and should normally be shown as a decimal or percentage.
- Counts include both historical and new-merchant transaction sources unless a
  result is explicitly grouped or filtered by `SOURCE_TYPE`.
- `NULL` ratios mean the denominator was zero; they do not mean zero cost.
- Merchant, card, category, city, state, and subsector values are anonymized IDs
  or categories.

## Base measures

| Metric | Definition | Snowflake expression | Unit / format | Notes |
|---|---|---|---|---|
| Transaction count | Number of fact rows in the selected scope. | `COUNT(*)` | Whole number | One row is treated as one transaction record. |
| Distinct card count | Unique non-null card IDs in scope. | `COUNT(DISTINCT CARD_ID)` | Whole number | A proxy for distinct cards, not people or customers. |
| Distinct merchant count | Unique non-null merchant IDs in scope. | `COUNT(DISTINCT MERCHANT_ID)` | Whole number | Missing merchant IDs are excluded. |
| Amount proxy | Absolute value of the normalized purchase amount. | `ABS(TRY_TO_DOUBLE(PURCHASE_AMOUNT))` | Unitless numeric | Non-negative analytical proxy; not money. |
| Total amount proxy | Sum of valid amount-proxy values. | `SUM(AMOUNT_PROXY)` | Unitless numeric | Snowflake `SUM` ignores null values. |
| Authorized transaction count | Fact rows where the source authorization flag is `Y`. | `SUM(CASE WHEN IS_AUTHORIZED THEN 1 ELSE 0 END)` | Whole number | `IS_AUTHORIZED` is true only for `Y`. |
| Unauthorized transaction count | Fact rows where `IS_AUTHORIZED` is false. | `SUM(CASE WHEN NOT IS_AUTHORIZED THEN 1 ELSE 0 END)` | Whole number | Includes any source value other than `Y`, including null or unexpected values. |

## Simulated cost model

The following deterministic model is defined in
`ELO_CORE.FACT_TRANSACTIONS`. It is intended to demonstrate an analytics and
agent workflow, not to estimate a real commercial fee schedule.

### Simulated processing fee

For a valid normalized amount:

```text
authorized transaction:
    0.10 + (AMOUNT_PROXY * 0.025)
    + (INSTALLMENTS * 0.01 when INSTALLMENTS > 1, otherwise 0)

unauthorized transaction:
    0

invalid/missing normalized purchase amount:
    NULL
```

### Simulated authorization-attempt fee

```text
authorized transaction:   0
unauthorized transaction: 0.02
```

### Derived cost KPIs

| Metric | Definition | Formula | Unit / format | Null behavior |
|---|---|---|---|---|
| Simulated total cost | Row-level sum of the two simulated fee components. | `COALESCE(SIMULATED_PROCESSING_FEE, 0) + COALESCE(SIMULATED_AUTH_ATTEMPT_FEE, 0)` | Simulated cost units | Invalid amounts can still produce `0` for authorized rows or `0.02` for unauthorized rows because fee components are coalesced. |
| Total simulated cost | Sum of row-level simulated total cost in scope. | `SUM(SIMULATED_TOTAL_COST)` | Simulated cost units | No null result when populated rows contain the non-null derived total. |
| Average simulated cost per transaction | Mean row-level simulated total cost. | `AVG(SIMULATED_TOTAL_COST)` | Simulated cost units per transaction | Uses all non-null row totals. |
| Simulated cost ratio | Total simulated cost divided by total amount proxy. | `SUM(SIMULATED_TOTAL_COST) / NULLIF(SUM(AMOUNT_PROXY), 0)` | Unitless decimal or percentage | Returns `NULL` when total amount proxy is zero. This is a ratio of simulated units to proxy units, not a real fee rate. |

## KPI view contracts

### `VW_COST_SUMMARY`

- **Grain:** exactly one row for the complete fact table.
- **Purpose:** portfolio-level counts, simulated cost measures, quality counts,
  and covered purchase-date range.
- **Filters:** none.
- **Date coverage:** `MIN(PURCHASE_DATE)` through `MAX(PURCHASE_DATE)` over valid
  parsed dates.
- **Quality measures:** missing card, missing merchant, invalid timestamp, and
  invalid amount row counts.

### `VW_MONTHLY_COST_TRENDS`

- **Grain:** one row per `YEAR_MONTH`, `MONTH_START_DATE`, and `SOURCE_TYPE`.
- **Purpose:** compare volume and simulated-cost movement over time and between
  `historical` and `new_merchant` records.
- **Date behavior:** invalid or missing purchase dates remain visible in a null
  date bucket because the fact-to-date join is a left join.
- **Safe comparison rule:** compare total metrics only across periods with
  comparable coverage; call out partial months when known.

### `VW_COST_BY_MERCHANT`

- **Grain:** one row per non-null `MERCHANT_ID` and its joined merchant
  attributes.
- **Purpose:** rank or compare merchants by volume, simulated cost, ratio, and
  first/last observed transaction date.
- **Filter:** excludes fact rows whose `MERCHANT_ID` is null.
- **Join behavior:** retains a transaction merchant even if no dimension record
  exists; its dimension attributes will be null.

### `VW_COST_BY_MERCHANT_CATEGORY`

- **Grain:** one row per resolved `MERCHANT_CATEGORY_ID` and `SUBSECTOR_ID` pair.
- **Purpose:** compare merchant-category and subsector groups.
- **Attribute precedence:** use the merchant dimension value first, then the fact
  value, then the literal `UNKNOWN`.
- **Caution:** `UNKNOWN` is a missing/unmatched grouping, not a genuine category.

### `VW_HIGH_COST_MERCHANTS`

- **Grain:** selected rows from `VW_COST_BY_MERCHANT`.
- **Candidate requirements:** `TRANSACTION_COUNT >= 100` and
  `TOTAL_AMOUNT_PROXY >= 5`.
- **High-cost rule:** simulated cost ratio is at or above the 90th percentile of
  ratios among merchants that satisfy the candidate requirements.
- **Interpretation:** this is a relative screening list, not proof of excessive
  fees, poor performance, or remediation opportunity. Ties can result in more
  than 10% of eligible merchants being returned.

### `VW_DATA_QUALITY_SUMMARY`

- **Grain:** exactly one row for the complete fact table.
- **Purpose:** surface the fact-row count, issue counts, missing-merchant rate,
  and valid date range before answering analytical questions.
- **Missing merchant row rate:**
  `MISSING_MERCHANT_ROWS / NULLIF(FACT_TRANSACTION_ROWS, 0)`, rounded to four
  decimal places.
- **Caution:** quality flags can overlap; their counts must not be added and
  treated as a distinct count of bad rows.

## Recommended display conventions

| Measure type | Recommended display |
|---|---|
| Counts | Whole numbers with thousands separators |
| Amount proxy | Up to four decimals; label “amount proxy units” |
| Simulated cost | Up to four decimals; label “simulated cost units” |
| Simulated cost ratio | Percentage with two decimal places, while retaining the unrounded value for ranking |
| Dates | ISO 8601 (`YYYY-MM-DD`) |

## Change control

Any modification to the fee constants, eligibility thresholds, grouping logic,
or null handling is a KPI-definition change. Update the SQL view or core model,
this document, the schema dictionary, validation queries, and agent tests in the
same change set.

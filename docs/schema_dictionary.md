# Schema Dictionary

## Platform overview

| Item | Value |
|---|---|
| Database | `MERCHANT_ANALYTICS_DB` |
| Compute warehouse | `MERCHANT_XS_WH` |
| Raw schema | `ELO_RAW` — source-shaped CSV landing tables |
| Core schema | `ELO_CORE` — typed dimensions and transaction fact |
| Analytics schema | `ELO_ANALYTICS` — approved KPI views |
| QA schema | `ELO_QA` — reserved for validation assets |

Data flows from `ELO_RAW` to `ELO_CORE` and then to `ELO_ANALYTICS`. User-facing
agents should query only approved analytics views through application tools.

## Naming and semantic conventions

- `_RAW` identifies source-shaped landing tables. Most source fields are stored
  as `VARCHAR` so parsing problems can be handled in the core layer.
- `_ID` values are anonymized identifiers, not descriptive labels.
- `_SK` is a warehouse surrogate key; `_NK_HASH` is a derived natural-key hash.
- `_FLAG` is a boolean indicator unless documented as the original source flag.
- `_TS` is a timestamp; `_DATE` is a calendar date; `_KEY` is a join key.
- `AMOUNT_PROXY` and all `SIMULATED_*` fields are analytical constructs and are
  not real currency or real processor costs.

## Core tables

### `ELO_CORE.DIM_CARD`

**Grain:** one row per `CARD_ID`.

| Column | Type | Nullability / key | Definition |
|---|---|---|---|
| `CARD_ID` | VARCHAR | Primary key; non-null by build filter | Anonymized card identifier. |
| `FIRST_ACTIVE_MONTH` | DATE | Nullable | First active month parsed as the first day of that month. |
| `FEATURE_1` | NUMBER | Nullable | Anonymized source card feature. |
| `FEATURE_2` | NUMBER | Nullable | Anonymized source card feature. |
| `FEATURE_3` | NUMBER | Nullable | Anonymized source card feature. |
| `LOYALTY_TARGET_RAW` | DOUBLE | Nullable | Training-set target value; absent for test and transaction-only cards. Preserve the `_RAW` label and do not invent business meaning. |
| `CARD_SOURCE` | VARCHAR | Non-null in build | Winning source record: `train`, `test`, or `transaction_only`. Train takes precedence over test during deduplication. |

### `ELO_CORE.DIM_MERCHANT`

**Grain:** one row per non-null `MERCHANT_ID`; the latest `LOAD_TS` wins during
deduplication.

| Column | Type | Nullability / key | Definition |
|---|---|---|---|
| `MERCHANT_ID` | VARCHAR | Primary key by intended grain | Anonymized merchant identifier. |
| `MERCHANT_GROUP_ID` | VARCHAR | Nullable | Anonymized merchant-group identifier. |
| `MERCHANT_CATEGORY_ID` | VARCHAR | Nullable | Anonymized merchant-category identifier. |
| `SUBSECTOR_ID` | VARCHAR | Nullable | Anonymized subsector identifier. |
| `CITY_ID` | VARCHAR | Nullable | Anonymized city identifier. |
| `STATE_ID` | VARCHAR | Nullable | Anonymized state identifier. |
| `CATEGORY_1` | VARCHAR | Nullable | Anonymized categorical merchant attribute. |
| `CATEGORY_2` | VARCHAR | Nullable | Anonymized categorical merchant attribute. |
| `CATEGORY_4` | VARCHAR | Nullable | Anonymized categorical merchant attribute. |
| `MOST_RECENT_SALES_RANGE` | VARCHAR | Nullable | Source-provided ordinal/range band for recent sales. |
| `MOST_RECENT_PURCHASES_RANGE` | VARCHAR | Nullable | Source-provided ordinal/range band for recent purchases. |
| `NUMERICAL_1` | DOUBLE | Nullable | Anonymized numeric merchant feature. |
| `NUMERICAL_2` | DOUBLE | Nullable | Anonymized numeric merchant feature. |
| `AVG_SALES_LAG3` | DOUBLE | Nullable | Source average-sales feature for the three-month lag window; infinity strings are converted to null. |
| `AVG_PURCHASES_LAG3` | DOUBLE | Nullable | Source average-purchases feature for the three-month lag window; infinity strings are converted to null. |
| `ACTIVE_MONTHS_LAG3` | NUMBER | Nullable | Source count of active months for the three-month lag window. |
| `AVG_SALES_LAG6` | DOUBLE | Nullable | Source average-sales feature for the six-month lag window; infinity strings are converted to null. |
| `AVG_PURCHASES_LAG6` | DOUBLE | Nullable | Source average-purchases feature for the six-month lag window; infinity strings are converted to null. |
| `ACTIVE_MONTHS_LAG6` | NUMBER | Nullable | Source count of active months for the six-month lag window. |
| `AVG_SALES_LAG12` | DOUBLE | Nullable | Source average-sales feature for the 12-month lag window; infinity strings are converted to null. |
| `AVG_PURCHASES_LAG12` | DOUBLE | Nullable | Source average-purchases feature for the 12-month lag window; infinity strings are converted to null. |
| `ACTIVE_MONTHS_LAG12` | NUMBER | Nullable | Source count of active months for the 12-month lag window. |
| `RAW_LOAD_TS` | TIMESTAMP_NTZ | Nullable | Landing timestamp of the selected raw merchant row. |

### `ELO_CORE.FACT_TRANSACTIONS`

**Grain:** one row per source transaction record from the union of historical
and new-merchant transactions. The model intentionally uses `UNION ALL` and does
not remove possible source duplicates.

| Column | Type | Nullability / key | Definition |
|---|---|---|---|
| `TRANSACTION_SK` | NUMBER | Surrogate key | Row number assigned by a deterministic-looking sort. It is not guaranteed to remain stable after a rebuild when tied rows exist. |
| `TRANSACTION_NK_HASH` | VARCHAR | Derived identifier | MD5 of selected source fields. It can collide for duplicate source rows and must not be treated as an enforced unique key. |
| `SOURCE_TYPE` | VARCHAR | Non-null in build | Transaction source: `historical` or `new_merchant`. |
| `AUTHORIZED_FLAG` | VARCHAR | Nullable | Original source authorization value. |
| `IS_AUTHORIZED` | BOOLEAN | Non-null in build | True only when `AUTHORIZED_FLAG = 'Y'`; false otherwise. |
| `CARD_ID` | VARCHAR | Nullable; intended FK to `DIM_CARD` | Anonymized card identifier. |
| `MERCHANT_ID` | VARCHAR | Nullable; intended FK to `DIM_MERCHANT` | Anonymized merchant identifier. |
| `CITY_ID` | VARCHAR | Nullable | Transaction-level anonymized city identifier. |
| `STATE_ID` | VARCHAR | Nullable | Transaction-level anonymized state identifier. |
| `MERCHANT_CATEGORY_ID` | VARCHAR | Nullable | Transaction-level anonymized merchant category. |
| `SUBSECTOR_ID` | VARCHAR | Nullable | Transaction-level anonymized subsector. |
| `CATEGORY_1` | VARCHAR | Nullable | Anonymized transaction categorical feature. |
| `CATEGORY_2` | VARCHAR | Nullable | Anonymized transaction categorical feature. |
| `CATEGORY_3` | VARCHAR | Nullable | Anonymized transaction categorical feature. |
| `INSTALLMENTS` | NUMBER | Nullable | Parsed source installment value. Treat unusual values as source data requiring validation. |
| `MONTH_LAG` | NUMBER | Nullable | Source relative-month feature; not a calendar month. |
| `PURCHASE_AMOUNT_NORMALIZED` | DOUBLE | Nullable | Parsed anonymized/normalized purchase-amount feature; not currency. |
| `AMOUNT_PROXY` | DOUBLE | Nullable | Absolute value of `PURCHASE_AMOUNT_NORMALIZED`; non-negative and not currency. |
| `PURCHASE_TS` | TIMESTAMP_NTZ | Nullable | Parsed source purchase timestamp without timezone. |
| `PURCHASE_DATE` | DATE | Nullable | Calendar date derived from `PURCHASE_TS`. |
| `DATE_KEY` | NUMBER | Nullable; intended FK to `DIM_DATE` | Date in `YYYYMMDD` numeric form. |
| `SIMULATED_PROCESSING_FEE` | DOUBLE | Nullable | Artificial processing-cost component defined in the KPI contract. |
| `SIMULATED_AUTH_ATTEMPT_FEE` | NUMBER / DOUBLE | Non-null in build | Artificial authorization-attempt component: `0.02` when unauthorized, else `0`. |
| `SIMULATED_TOTAL_COST` | NUMBER / DOUBLE | Non-null in build | Coalesced sum of both artificial fee components. |
| `MISSING_CARD_FLAG` | BOOLEAN | Non-null in build | True when source `CARD_ID` is null. This does not identify unmatched non-null cards. |
| `MISSING_MERCHANT_FLAG` | BOOLEAN | Non-null in build | True when source `MERCHANT_ID` is null. This does not identify unmatched non-null merchants. |
| `INVALID_PURCHASE_TS_FLAG` | BOOLEAN | Non-null in build | True when the source purchase timestamp cannot be parsed or is null. |
| `INVALID_PURCHASE_AMOUNT_FLAG` | BOOLEAN | Non-null in build | True when the source purchase amount cannot be parsed or is null. |
| `RAW_LOAD_TS` | TIMESTAMP_NTZ | Nullable | Landing timestamp inherited from the raw record. |

### `ELO_CORE.DIM_DATE`

**Grain:** one row per valid purchase date present in the fact table.

| Column | Type | Nullability / key | Definition |
|---|---|---|---|
| `DATE_KEY` | NUMBER | Primary key | Calendar date formatted as numeric `YYYYMMDD`. |
| `DATE_DAY` | DATE | Non-null | Calendar date. |
| `YEAR_NUMBER` | NUMBER | Non-null | Four-digit calendar year. |
| `QUARTER_NUMBER` | NUMBER | Non-null | Calendar quarter, 1–4. |
| `MONTH_NUMBER` | NUMBER | Non-null | Calendar month, 1–12. |
| `YEAR_MONTH` | VARCHAR | Non-null | Calendar month formatted `YYYY-MM`. |
| `MONTH_START_DATE` | DATE | Non-null | First day of the calendar month. |
| `WEEK_START_DATE` | DATE | Non-null | Snowflake week start for `DATE_DAY`; result depends on the account/session week policy. |
| `DAY_OF_WEEK_ISO` | NUMBER | Non-null | ISO weekday number, Monday 1 through Sunday 7. |

## Analytics views

### View inventory and grain

| View | Grain | Primary use |
|---|---|---|
| `VW_COST_SUMMARY` | One row overall | Portfolio overview and top-level quality counts |
| `VW_MONTHLY_COST_TRENDS` | Month × source type | Time trends |
| `VW_COST_BY_MERCHANT` | Merchant × joined merchant attributes | Merchant comparison |
| `VW_COST_BY_MERCHANT_CATEGORY` | Resolved category × subsector | Segment comparison |
| `VW_HIGH_COST_MERCHANTS` | Eligible high-ratio merchant | Relative screening |
| `VW_DATA_QUALITY_SUMMARY` | One row overall | Data-quality context |

### Shared metric columns

| Column | Appears in | Definition |
|---|---|---|
| `TRANSACTION_COUNT` | Summary, monthly, merchant, category | Fact-row count in the view grain. |
| `DISTINCT_CARD_ID_COUNT` | Summary | Unique non-null card count. |
| `DISTINCT_CARD_COUNT` | Monthly, merchant, category | Unique non-null card count. |
| `DISTINCT_MERCHANT_ID_COUNT` | Summary | Unique non-null merchant count. |
| `DISTINCT_MERCHANT_COUNT` | Monthly, category | Unique non-null merchant count. |
| `TOTAL_AMOUNT_PROXY` | Summary, monthly, merchant, category | Sum of non-null amount proxy values. |
| `TOTAL_SIMULATED_COST` | Summary, monthly, merchant, category | Sum of artificial total-cost values. |
| `AVG_SIMULATED_COST_PER_TRANSACTION` | Summary, merchant | Average artificial total cost per fact row. |
| `AVG_COST_PER_TRANSACTION` | Monthly, category | Same semantic measure as average simulated cost; shortened physical name. |
| `SIMULATED_COST_RATIO` | Summary, monthly, merchant, category | Total simulated cost divided by total amount proxy, null for a zero denominator. |

### View-specific columns

| View | Column | Definition |
|---|---|---|
| `VW_COST_SUMMARY` | `AUTHORIZED_TRANSACTION_COUNT` | Rows where `IS_AUTHORIZED` is true. |
| `VW_COST_SUMMARY` | `UNAUTHORIZED_TRANSACTION_COUNT` | Rows where `IS_AUTHORIZED` is false. |
| `VW_COST_SUMMARY` | `MISSING_CARD_ROWS` | Rows with null card ID. |
| `VW_COST_SUMMARY` | `MISSING_MERCHANT_ROWS` | Rows with null merchant ID. |
| `VW_COST_SUMMARY` | `INVALID_PURCHASE_TS_ROWS` | Rows with invalid or missing parsed timestamp. |
| `VW_COST_SUMMARY` | `INVALID_PURCHASE_AMOUNT_ROWS` | Rows with invalid or missing parsed amount. |
| `VW_COST_SUMMARY` | `MIN_PURCHASE_DATE`, `MAX_PURCHASE_DATE` | Earliest and latest valid purchase date. |
| `VW_MONTHLY_COST_TRENDS` | `YEAR_MONTH`, `MONTH_START_DATE` | Calendar-month grouping fields; null for unparseable dates. |
| `VW_MONTHLY_COST_TRENDS` | `SOURCE_TYPE` | `historical` or `new_merchant`. |
| `VW_COST_BY_MERCHANT` | Merchant attribute columns | Attributes from `DIM_MERCHANT`; nullable for unmatched merchants. |
| `VW_COST_BY_MERCHANT` | `FIRST_TRANSACTION_DATE`, `LAST_TRANSACTION_DATE` | Valid observed date range for that merchant. |
| `VW_COST_BY_MERCHANT_CATEGORY` | `MERCHANT_CATEGORY_ID`, `SUBSECTOR_ID` | Dimension value, else fact value, else `UNKNOWN`. |
| `VW_DATA_QUALITY_SUMMARY` | `FACT_TRANSACTION_ROWS` | Total fact-row count. |
| `VW_DATA_QUALITY_SUMMARY` | Quality count columns | Counts of each independently evaluated quality flag. |
| `VW_DATA_QUALITY_SUMMARY` | `MISSING_MERCHANT_ROW_RATE` | Missing-merchant rows divided by all fact rows, rounded to four decimals. |
| `VW_DATA_QUALITY_SUMMARY` | `MIN_PURCHASE_DATE`, `MAX_PURCHASE_DATE` | Valid fact-date coverage. |

`VW_HIGH_COST_MERCHANTS` inherits all columns from
`VW_COST_BY_MERCHANT`; its row-selection contract is defined in
`docs/kpi_definitions.md`.

## Raw landing tables

Raw tables are retained for lineage, ingestion validation, and rebuilding the
core model. They are not approved agent query sources.

| Table | Grain / source role | Notable fields |
|---|---|---|
| `ELO_RAW.HISTORICAL_TRANSACTIONS_RAW` | One source historical transaction record | Authorization, card, merchant, location/category features, installments, month lag, normalized purchase amount, purchase date, `LOAD_TS` |
| `ELO_RAW.NEW_MERCHANT_TRANSACTIONS_RAW` | One source new-merchant transaction record | Same source columns as historical transactions plus `LOAD_TS` |
| `ELO_RAW.MERCHANTS_RAW` | Source merchant record | Merchant IDs and anonymized categorical, numerical, lag-window, location, and range features plus `LOAD_TS` |
| `ELO_RAW.TRAIN_RAW` | Source training card record | Card ID, first active month, three features, target, `LOAD_TS` |
| `ELO_RAW.TEST_RAW` | Source test card record | First active month, card ID, and three features; current DDL does not add `LOAD_TS` |

## Relationships and known constraints

| From | To | Join | Enforcement |
|---|---|---|---|
| `FACT_TRANSACTIONS.CARD_ID` | `DIM_CARD.CARD_ID` | Many-to-one when non-null and matched | Snowflake informational/rely constraint; validate in SQL. |
| `FACT_TRANSACTIONS.MERCHANT_ID` | `DIM_MERCHANT.MERCHANT_ID` | Many-to-one when non-null and matched | Snowflake informational/rely constraint; unmatched merchants can exist. |
| `FACT_TRANSACTIONS.DATE_KEY` | `DIM_DATE.DATE_KEY` | Many-to-one for valid parsed dates | Snowflake informational/rely constraint; invalid dates remain null. |

Snowflake standard-table primary and foreign keys are informational rather than
enforced. The validation suite, not the declaration alone, establishes whether
the modeled relationships currently hold.

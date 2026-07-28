USE ROLE ACCOUNTADMIN;
USE WAREHOUSE MERCHANT_XS_WH;
USE DATABASE MERCHANT_ANALYTICS_DB;

-- 1. Raw transaction rows should equal core fact rows

SELECT
    'raw_transaction_rows' AS check_name,
    (
        SELECT COUNT(*) FROM ELO_RAW.HISTORICAL_TRANSACTIONS_RAW
    ) +
    (
        SELECT COUNT(*) FROM ELO_RAW.NEW_MERCHANT_TRANSACTIONS_RAW
    ) AS row_count

UNION ALL

SELECT
    'core_fact_transaction_rows' AS check_name,
    COUNT(*) AS row_count
FROM ELO_CORE.FACT_TRANSACTIONS;


-- 2. Dimension uniqueness checks

SELECT
    'dim_card_uniqueness' AS check_name,
    COUNT(*) AS row_count,
    COUNT(DISTINCT CARD_ID) AS distinct_key_count,
    COUNT(*) - COUNT(DISTINCT CARD_ID) AS duplicate_key_count
FROM ELO_CORE.DIM_CARD;

SELECT
    'dim_merchant_uniqueness' AS check_name,
    COUNT(*) AS row_count,
    COUNT(DISTINCT MERCHANT_ID) AS distinct_key_count,
    COUNT(*) - COUNT(DISTINCT MERCHANT_ID) AS duplicate_key_count
FROM ELO_CORE.DIM_MERCHANT;


-- 3. Fact data-quality flags

SELECT
    COUNT(*) AS fact_rows,
    SUM(CASE WHEN MISSING_CARD_FLAG THEN 1 ELSE 0 END) AS missing_card_rows,
    SUM(CASE WHEN MISSING_MERCHANT_FLAG THEN 1 ELSE 0 END) AS missing_merchant_rows,
    SUM(CASE WHEN INVALID_PURCHASE_TS_FLAG THEN 1 ELSE 0 END) AS invalid_purchase_ts_rows,
    SUM(CASE WHEN INVALID_PURCHASE_AMOUNT_FLAG THEN 1 ELSE 0 END) AS invalid_purchase_amount_rows
FROM ELO_CORE.FACT_TRANSACTIONS;


-- 4. Referential integrity checks

SELECT
    COUNT(*) AS fact_rows,

    COUNT_IF(f.CARD_ID IS NULL) AS fact_rows_with_null_card_id,

    COUNT_IF(
        f.CARD_ID IS NOT NULL
        AND c.CARD_ID IS NULL
    ) AS fact_rows_without_dim_card,

    COUNT_IF(f.MERCHANT_ID IS NULL) AS fact_rows_with_null_merchant_id,

    COUNT_IF(
        f.MERCHANT_ID IS NOT NULL
        AND m.MERCHANT_ID IS NULL
    ) AS fact_rows_without_dim_merchant

FROM ELO_CORE.FACT_TRANSACTIONS f
LEFT JOIN ELO_CORE.DIM_CARD c
    ON f.CARD_ID = c.CARD_ID
LEFT JOIN ELO_CORE.DIM_MERCHANT m
    ON f.MERCHANT_ID = m.MERCHANT_ID;


-- 5. Fee sanity checks


SELECT
    COUNT(*) AS fact_rows,
    SUM(AMOUNT_PROXY) AS total_amount_proxy,
    SUM(SIMULATED_TOTAL_COST) AS total_simulated_cost,
    AVG(SIMULATED_TOTAL_COST) AS avg_simulated_cost_per_transaction,
    MIN(SIMULATED_TOTAL_COST) AS min_simulated_cost,
    MAX(SIMULATED_TOTAL_COST) AS max_simulated_cost
FROM ELO_CORE.FACT_TRANSACTIONS;

/*
6. Check if missing_ids are valid to see if reason of so much missing data
is because of the lack of test_RAW
*/

SELECT
    COUNT(*) AS missing_fact_rows,
    COUNT(DISTINCT f.CARD_ID) AS missing_distinct_card_ids,
    COUNT_IF(f.CARD_ID LIKE 'C_ID_%') AS missing_rows_with_valid_card_format
FROM ELO_CORE.FACT_TRANSACTIONS f
LEFT JOIN ELO_CORE.DIM_CARD c
    ON f.CARD_ID = c.CARD_ID
WHERE f.CARD_ID IS NOT NULL
  AND c.CARD_ID IS NULL;

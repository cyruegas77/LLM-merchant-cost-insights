USE ROLE ACCOUNTADMIN;
USE WAREHOUSE MERCHANT_XS_WH;
USE DATABASE MERCHANT_ANALYTICS_DB;
USE SCHEMA ELO_RAW;

SELECT 'HISTORICAL_TRANSACTIONS_RAW' as table_name, COUNT(*) as row_count
from HISTORICAL_TRANSACTIONS_RAW
UNION ALL
SELECT 'NEW_MERCHANT_TRANSACTIONS_RAW', COUNT(*) 
from NEW_MERCHANT_TRANSACTIONS_RAW
UNION ALL
SELECT 'MERCHANTS_RAW', COUNT(*)
from MERCHANTS_RAW
UNION ALL
SELECT 'TRAIN_RAW', COUNT(*)
from TRAIN_RAW
UNION ALL
SELECT 'TEST_RAW',  COUNT(*)
from TEST_RAW;

SELECT
    'TRAIN_RAW' as table_name,
    COUNT(*) as row_count,
    COUNT(distinct CARD_ID) as distinct_card_ids,
    COUNT(*) - COUNT(DISTINCT CARD_ID) as duplicate_card_rows
from TRAIN_RAW;

SELECT
    'TRAIN_RAW' as table_name,
    COUNT(*) as row_count,
    COUNT(distinct CARD_ID) as distinct_card_ids,
    COUNT(*) - COUNT(DISTINCT CARD_ID) as duplicate_card_rows
from TEST_RAW;

SELECT
    'MERCHANTS_RAW' as table_name,
    COUNT(*) as row_count,
    COUNT(distinct MERCHANT_ID) as distinct_card_ids,
    COUNT(*) - COUNT(DISTINCT MERCHANT_ID) as duplicate_card_rows
from MERCHANTS_RAW;

SELECT
    'HISTORICAL_TRANSACTIONS_RAW' as table_name,
    COUNT(*) as row_count,
    SUM(CASE WHEN CARD_ID IS NULL THEN 1 ELSE 0 END) as null_card_id_rows,
    SUM(CASE WHEN MERCHANT_ID IS NULL THEN 1 ELSE 0 END) as null_merchant_id_rows,
    SUM(CASE WHEN PURCHASE_DATE IS NULL THEN 1 ELSE 0 END) as null_purchase_date_rows,
    SUM(CASE WHEN PURCHASE_AMOUNT IS NULL THEN 1 ELSE 0 END) as null_purchase_amount_rows
from HISTORICAL_TRANSACTIONS_RAW;

SELECT
    'NEW_MERCHANT_TRANSACTIONS_RAW' as table_name,
    COUNT(*) as row_count,
    SUM(CASE WHEN CARD_ID IS NULL THEN 1 ELSE 0 END) as null_card_id_rows,
    SUM(CASE WHEN MERCHANT_ID IS NULL THEN 1 ELSE 0 END) as null_merchant_id_rows,
    SUM(CASE WHEN PURCHASE_DATE IS NULL THEN 1 ELSE 0 END) as null_purchase_date_rows,
    SUM(CASE WHEN PURCHASE_AMOUNT IS NULL THEN 1 ELSE 0 END) as null_purchase_amount_rows
from NEW_MERCHANT_TRANSACTIONS_RAW;

SELECT
    COUNT(*) AS row_count,
    COUNT_IF(FIRST_ACTIVE_MONTH RLIKE '^[0-9]{4}-[0-9]{2}$') AS valid_first_active_month,
    COUNT_IF(CARD_ID LIKE 'C_ID_%') AS valid_card_id,
    COUNT_IF(TRY_TO_NUMBER(FEATURE_1) IS NOT NULL) AS valid_feature_1,
    COUNT_IF(TRY_TO_NUMBER(FEATURE_2) IS NOT NULL) AS valid_feature_2,
    COUNT_IF(TRY_TO_NUMBER(FEATURE_3) IS NOT NULL) AS valid_feature_3,
    COUNT_IF(TRY_TO_DOUBLE(TARGET) IS NOT NULL) AS valid_target
FROM ELO_RAW.TRAIN_RAW;

SELECT
    COUNT(*) AS row_count,
    COUNT_IF(FIRST_ACTIVE_MONTH RLIKE '^[0-9]{4}-[0-9]{2}$') AS valid_first_active_month,
    COUNT_IF(CARD_ID LIKE 'C_ID_%') AS valid_card_id,
    COUNT_IF(TRY_TO_NUMBER(FEATURE_1) IS NOT NULL) AS valid_feature_1,
    COUNT_IF(TRY_TO_NUMBER(FEATURE_2) IS NOT NULL) AS valid_feature_2,
    COUNT_IF(TRY_TO_NUMBER(FEATURE_3) IS NOT NULL) AS valid_feature_3,
FROM ELO_RAW.TEST_RAW;

SELECT
    COUNT(*) AS row_count,
    COUNT_IF(AUTHORIZED_FLAG IN ('Y', 'N')) AS valid_authorized_flag,
    COUNT_IF(CARD_ID LIKE 'C_ID_%') AS valid_card_id,
    COUNT_IF(MERCHANT_ID LIKE 'M_ID_%') AS valid_merchant_id,
    COUNT_IF(TRY_TO_DOUBLE(PURCHASE_AMOUNT) IS NOT NULL) AS valid_purchase_amount,
    COUNT_IF(TRY_TO_TIMESTAMP_NTZ(PURCHASE_DATE) IS NOT NULL) AS valid_purchase_date
FROM ELO_RAW.HISTORICAL_TRANSACTIONS_RAW;

SELECT
    COUNT(*) AS row_count,
    COUNT_IF(AUTHORIZED_FLAG IN ('Y', 'N')) AS valid_authorized_flag,
    COUNT_IF(CARD_ID LIKE 'C_ID_%') AS valid_card_id,
    COUNT_IF(MERCHANT_ID LIKE 'M_ID_%') AS valid_merchant_id,
    COUNT_IF(TRY_TO_DOUBLE(PURCHASE_AMOUNT) IS NOT NULL) AS valid_purchase_amount,
    COUNT_IF(TRY_TO_TIMESTAMP_NTZ(PURCHASE_DATE) IS NOT NULL) AS valid_purchase_date
FROM ELO_RAW.NEW_MERCHANT_TRANSACTIONS_RAW;

SELECT
    COUNT(*) AS row_count,
    COUNT_IF(MERCHANT_ID LIKE 'M_ID_%') AS valid_merchant_id,
    COUNT_IF(TRY_TO_NUMBER(MERCHANT_GROUP_ID) IS NOT NULL) AS valid_merchant_group_id,
    COUNT_IF(TRY_TO_NUMBER(MERCHANT_CATEGORY_ID) IS NOT NULL) AS valid_merchant_category_id,
    COUNT_IF(TRY_TO_NUMBER(SUBSECTOR_ID) IS NOT NULL) AS valid_subsector_id
FROM ELO_RAW.MERCHANTS_RAW;
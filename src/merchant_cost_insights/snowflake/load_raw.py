from pathlib import Path

from merchant_cost_insights.snowflake.connection import get_snowflake_connection

STAGE_NAME = "ELO_STAGE"

LOAD_CONFIGS = {
    "historical_transactions": {
        "file_name": "historical_transactions.csv",
        "table_name": "HISTORICAL_TRANSACTIONS_RAW",
        "columns": [
            "AUTHORIZED_FLAG",
            "CARD_ID",
            "CITY_ID",
            "CATEGORY_1",
            "INSTALLMENTS",
            "CATEGORY_3",
            "MERCHANT_CATEGORY_ID",
            "MERCHANT_ID",
            "MONTH_LAG",
            "PURCHASE_AMOUNT",
            "PURCHASE_DATE",
            "CATEGORY_2",
            "STATE_ID",
            "SUBSECTOR_ID",
        ]
    },
    "merchants":{
        "file_name": "merchants.csv",
        "table_name": "MERCHANTS_RAW",
        "columns": [
            "MERCHANT_ID",
            "MERCHANT_GROUP_ID",
            "MERCHANT_CATEGORY_ID",
            "SUBSECTOR_ID",
            "NUMERICAL_1",
            "NUMERICAL_2",
            "CATEGORY_1",
            "MOST_RECENT_SALES_RANGE",
            "MOST_RECENT_PURCHASES_RANGE",
            "AVG_SALES_LAG3",
            "AVG_PURCHASES_LAG3",
            "ACTIVE_MONTHS_LAG3",
            "AVG_SALES_LAG6",
            "AVG_PURCHASES_LAG6",
            "ACTIVE_MONTHS_LAG6",
            "AVG_SALES_LAG12",
            "AVG_PURCHASES_LAG12",
            "ACTIVE_MONTHS_LAG12",
            "CATEGORY_4",
            "CITY_ID",
            "STATE_ID",
            "CATEGORY_2",
        ]
    },
    "new_merchant_transactions": {
        "file_name": "new_merchant_transactions.csv",
        "table_name": "NEW_MERCHANT_TRANSACTIONS_RAW",
        "columns": [
            "AUTHORIZED_FLAG",
            "CARD_ID",
            "CITY_ID",
            "CATEGORY_1",
            "INSTALLMENTS",
            "CATEGORY_3",
            "MERCHANT_CATEGORY_ID",
            "MERCHANT_ID",
            "MONTH_LAG",
            "PURCHASE_AMOUNT",
            "PURCHASE_DATE",
            "CATEGORY_2",
            "STATE_ID",
            "SUBSECTOR_ID",
        ]
    },
    "train": {
        "file_name": "train.csv",
        "table_name": "TRAIN_RAW",
        "columns": [
            "FIRST_ACTIVE_MONTH",
            "CARD_ID",
            "FEATURE_1",
            "FEATURE_2",
            "FEATURE_3",
            "TARGET",
        ]
    },
    "test": {
        "file_name": "test.csv",
        "table_name": "TEST_RAW",
        "columns": [
            "FIRST_ACTIVE_MONTH",
            "CARD_ID",
            "FEATURE_1",
            "FEATURE_2",
            "FEATURE_3",
        ],
    },
}

def local_path_to_snowflake_uri(path: Path) -> str:
    """
    Convert the local path into a Snowflake compatible file URI.
    """
    return f"file://{path.resolve().as_posix()}"

def load_one_file(cur, data_dir: Path, dataset_name: str, config: dict):
    file_path = data_dir / config['file_name']

    if not file_path.exists():
        raise FileNotFoundError(f"Missing file:{file_path}")
    
    table_name = config['table_name']
    columns = config['columns']
    column_list = ", ".join(columns)

    stage_folder = dataset_name
    file_uri = local_path_to_snowflake_uri(file_path)

    print(f"\nLoading {dataset_name}")
    print(f"Local file: {file_path}")
    print(f"Target table: {table_name}")

    # Clear target variable before reloading
    cur.execute(f"TRUNCATE TABLE {table_name};")

    # Upload the local file into Snowflake internal stage.
    # Quotes around the file URI to help with spaces in paths

    put_sql = (
        f"PUT '{file_uri}' @{STAGE_NAME}/{stage_folder} "
        f"AUTO_COMPRESS = TRUE OVERWRITE = TRUE;"
    )
    cur.execute(put_sql)

    copy_sql = f"""
        COPY INTO {table_name} ({column_list})
        FROM @{STAGE_NAME}/{stage_folder}
        FILE_FORMAT = (FORMAT_NAME = ELO_CSV_FORMAT)
        ON_ERROR = 'CONTINUE';
    """
    cur.execute(copy_sql)

    cur.execute(f"SELECT COUNT(*) FROM {table_name};")
    row_count = cur.fetchone()[0]

    print(f"Loaded rows in {table_name}: {row_count}")

def load_all_raw_files(data_dir: Path):
    conn = get_snowflake_connection(schema= "ELO_RAW")

    try: 
        cur = conn.cursor()

        cur.execute('USE DATABASE MERCHANT_ANALYTICS_DB;')
        cur.execute('USE SCHEMA ELO_RAW;')
        cur.execute('USE WAREHOUSE MERCHANT_XS_WH')

        load_order = [
            'test',
            'train',
            'merchants',
            'new_merchant_transactions',
            'historical_transactions',
        ]

        for dataset_name in load_order:
            load_one_file(
                cur=cur,
                data_dir=data_dir,
                dataset_name=dataset_name,
                config=LOAD_CONFIGS[dataset_name],
            )
    finally:
        conn.close()
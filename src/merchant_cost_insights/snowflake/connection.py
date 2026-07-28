import os
from dotenv import load_dotenv
import snowflake.connector

def get_snowflake_connection(schema:str | None = None):
    """ 
    Creates a connection to Snowflake using the environment variables

    This keeps credentials out of the source code and gives the rest of the
    project a standardized way to connect to Snowflake.
    """

    load_dotenv()

    required_vars = [
        "SNOWFLAKE_USER",
        "SNOWFLAKE_PASSWORD",
        "SNOWFLAKE_ACCOUNT",
        "SNOWFLAKE_WAREHOUSE",
        "SNOWFLAKE_DATABASE",
        "SNOWFLAKE_SCHEMA",
        "SNOWFLAKE_ROLE",
    ]

    missing = [var for var in required_vars if not os.getenv(var)]

    if missing:
        raise EnvironmentError(
            f"Missing required Snowflake environment variables: {missing}"
        )
    
    conn = snowflake.connector.connect(
        user=os.getenv("SNOWFLAKE_USER"),
        password=os.getenv("SNOWFLAKE_PASSWORD"),
        account=os.getenv("SNOWFLAKE_ACCOUNT"),
        warehouse=os.getenv("SNOWFLAKE_WAREHOUSE"),
        database=os.getenv("SNOWFLAKE_DATABASE"),
        schema=schema or os.getenv("SNOWFLAKE_SCHEMA"),
        role=os.getenv("SNOWFLAKE_ROLE"),
        session_parameters={
            "QUERY_TAG": "merchant_cost_insights_local_dev",
        },
    ) 
    return conn 
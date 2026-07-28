"""Apply the repository's approved KPI view definitions to Snowflake."""

from io import StringIO
from pathlib import Path

from merchant_cost_insights.snowflake.connection import get_snowflake_connection


KPI_VIEW_SQL = Path(__file__).resolve().parents[1] / "sql" / "07_create_kpi_views.sql"


def main() -> None:
    sql_text = KPI_VIEW_SQL.read_text(encoding="utf-8")
    connection = get_snowflake_connection(schema="ELO_ANALYTICS")

    try:
        statement_count = 0
        for cursor in connection.execute_stream(StringIO(sql_text)):
            statement_count += 1
            cursor.close()

        print(f"Applied {statement_count} statements from {KPI_VIEW_SQL.name}.")
    finally:
        connection.close()


if __name__ == "__main__":
    main()

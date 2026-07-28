from merchant_cost_insights.snowflake.connection import get_snowflake_connection
# Check if you have two factor authentication enabled on your account. If so you will need to use the DUO app to approve the connection.

def main():
    conn = get_snowflake_connection()

    try:
        cur = conn.cursor()
        cur.execute("SELECT CURRENT_USER(), CURRENT_ROLE(), CURRENT_DATABASE(), CURRENT_SCHEMA();")
        result = cur.fetchone()

        print('Snowflake connection successful!')
        print(f'Current User: {result[0]}')
        print(f'Current Role: {result[1]}')
        print(f'Current Database: {result[2]}')
        print(f'Current Schema: {result[3]}')

    finally:
        conn.close()

if __name__ == "__main__":
    main()
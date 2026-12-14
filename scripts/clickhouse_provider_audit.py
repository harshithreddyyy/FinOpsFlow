
import os
import clickhouse_connect

password = os.getenv("CLICKHOUSE_PASSWORD")

if password is None:
    raise RuntimeError("CLICKHOUSE_PASSWORD is not set.")

client = clickhouse_connect.get_client(
    host="localhost",
    port=8123,
    username="default",
    password=password
)

try:
    result = client.query("""
        SELECT
            Provider,
            COUNT(*) AS TotalRecords,
            ROUND(SUM(EffectiveCost), 2) AS TotalEffectiveCost,
            COUNT(DISTINCT ServiceCategory) AS ServiceCategories
        FROM finopsflow.focus_billing
        GROUP BY Provider
        ORDER BY Provider
    """)

    print("\nCLICKHOUSE PROVIDER AUDIT\n")
    print(
        f"{'Provider':<15}"
        f"{'Records':<15}"
        f"{'Effective Cost':<20}"
        f"{'Categories':<15}"
    )

    for row in result.result_rows:
        print(
            f"{row[0]:<15}"
            f"{row[1]:<15}"
            f"{row[2]:<20}"
            f"{row[3]:<15}"
        )

finally:
    client.close()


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
    query = """
        SELECT
            Provider,
            ServiceName,
            ServiceCategory,
            ChargeCategory,
            ChargeDescription,
            COUNT(*) AS Records
        FROM finopsflow.focus_billing
        WHERE
            (Provider = 'AWS' AND ServiceName = 'AmazonEC2')
            OR
            (Provider = 'Azure' AND ServiceName = 'Virtual Machines')
        GROUP BY
            Provider,
            ServiceName,
            ServiceCategory,
            ChargeCategory,
            ChargeDescription
        ORDER BY
            Provider,
            ServiceCategory
        LIMIT 30
    """

    result = client.query(query)

    print("\nNORMALIZATION ISSUE INSPECTION\n")

    for row in result.result_rows:
        print(row)

finally:
    client.close()

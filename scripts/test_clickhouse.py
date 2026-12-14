
import os
import clickhouse_connect

password = os.getenv("CLICKHOUSE_PASSWORD")

if not password:
    raise RuntimeError("CLICKHOUSE_PASSWORD is not set in this terminal.")

try:
    client = clickhouse_connect.get_client(
        host="localhost",
        port=8123,
        username="default",
        password=password
    )

    result = client.query("SELECT version()")

    print("CLICKHOUSE CONNECTION SUCCESSFUL!")
    print("ClickHouse Version:", result.result_rows[0][0])

    client.close()

except Exception as error:
    print("CLICKHOUSE CONNECTION FAILED!")
    print(error)

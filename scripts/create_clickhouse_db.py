
import os
import clickhouse_connect

# Read password securely from environment variable
password = os.getenv("CLICKHOUSE_PASSWORD")

if password is None:
    raise RuntimeError(
        "CLICKHOUSE_PASSWORD is not set. "
        "Set it in your PowerShell terminal first."
    )

try:
    # Connect to ClickHouse
    client = clickhouse_connect.get_client(
        host="localhost",
        port=8123,
        username="default",
        password=password
    )

    # Create database
    client.command(
        "CREATE DATABASE IF NOT EXISTS finopsflow"
    )

    print("FinOpsFlow database created successfully!")

    # Display available databases
    databases = client.query("SHOW DATABASES")

    print("\nAvailable databases:")

    for row in databases.result_rows:
        print(row[0])

    client.close()

except Exception as error:
    print("CLICKHOUSE DATABASE SETUP FAILED!")
    print(error)

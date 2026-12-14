
import os
import duckdb
import clickhouse_connect

# Get ClickHouse password
password = os.getenv("CLICKHOUSE_PASSWORD")

if password is None:
    raise RuntimeError("CLICKHOUSE_PASSWORD is not set.")

# Connect to ClickHouse
client = clickhouse_connect.get_client(
    host="localhost",
    port=8123,
    username="default",
    password=password
)

# Create FOCUS billing table
create_table_sql = """
CREATE TABLE IF NOT EXISTS finopsflow.focus_billing
(
    BillingAccountId Nullable(String),
    BillingCurrency Nullable(String),
    BillingPeriodStart Nullable(DateTime64(6, 'UTC')),
    BillingPeriodEnd Nullable(DateTime64(6, 'UTC')),
    ChargeCategory Nullable(String),
    ChargeClass Nullable(String),
    ChargeDescription Nullable(String),
    ChargePeriodStart Nullable(DateTime64(6, 'UTC')),
    ChargePeriodEnd Nullable(DateTime64(6, 'UTC')),
    ConsumedQuantity Nullable(Float64),
    ConsumedUnit Nullable(String),
    EffectiveCost Nullable(Float64),
    BilledCost Nullable(Float64),
    Provider Nullable(String),
    Publisher Nullable(String),
    RegionId Nullable(String),
    ResourceId Nullable(String),
    ServiceCategory Nullable(String),
    ServiceName Nullable(String),
    SubAccountId Nullable(String)
)
ENGINE = MergeTree
ORDER BY tuple()
"""

try:
    client.command(create_table_sql)
    print("FOCUS billing table created successfully!")

    # Read existing Parquet data
    connection = duckdb.connect()

    dataframe = connection.execute("""
        SELECT *
        FROM read_parquet('data/parquet/focus_billing.parquet')
    """).fetchdf()

    connection.close()

    print("Parquet records found:", len(dataframe))

    # Clear previous data to avoid duplicate loading
    client.command("TRUNCATE TABLE finopsflow.focus_billing")

    # Insert data into ClickHouse
    client.insert_df(
        "focus_billing",
        dataframe,
        database="finopsflow"
    )

    print("FOCUS data loaded successfully!")

    # Verify record count
    result = client.query("""
        SELECT COUNT(*)
        FROM finopsflow.focus_billing
    """)

    print("ClickHouse records:", result.result_rows[0][0])

finally:
    client.close()

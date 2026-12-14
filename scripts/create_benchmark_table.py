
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
    client.command("""
        CREATE TABLE IF NOT EXISTS finopsflow.billing_benchmark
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
    """)

    print("Benchmark table created successfully!")

finally:
    client.close()

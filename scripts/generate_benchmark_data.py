
import os
import time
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
    # Clear old benchmark records
    client.command("""
        TRUNCATE TABLE finopsflow.billing_benchmark
    """)

    print("Starting 10-million-row benchmark generation...")

    start_time = time.perf_counter()

    client.command("""
        INSERT INTO finopsflow.billing_benchmark
        SELECT
            f.BillingAccountId,
            f.BillingCurrency,
            f.BillingPeriodStart,
            f.BillingPeriodEnd,
            f.ChargeCategory,
            f.ChargeClass,
            f.ChargeDescription,
            f.ChargePeriodStart,
            f.ChargePeriodEnd,
            f.ConsumedQuantity,
            f.ConsumedUnit,
            f.EffectiveCost,
            f.BilledCost,
            f.Provider,
            f.Publisher,
            f.RegionId,
            f.ResourceId,
            f.ServiceCategory,
            f.ServiceName,
            f.SubAccountId
        FROM finopsflow.focus_billing AS f
        CROSS JOIN numbers(500) AS n
    """)

    elapsed = time.perf_counter() - start_time

    count = client.query("""
        SELECT COUNT(*)
        FROM finopsflow.billing_benchmark
    """).result_rows[0][0]

    print("\nBENCHMARK GENERATION COMPLETE")
    print("Total records:", f"{count:,}")
    print("Generation time:", round(elapsed, 2), "seconds")

finally:
    client.close()

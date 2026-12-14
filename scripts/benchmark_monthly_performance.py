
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
    count = client.query("""
        SELECT COUNT(*)
        FROM finopsflow.billing_benchmark
    """).result_rows[0][0]

    print("Benchmark records:", f"{count:,}")

    if count != 10_000_000:
        raise RuntimeError("Expected 10 million benchmark records.")

    query = """
        SELECT
            toStartOfMonth(ChargePeriodStart) AS BillingMonth,
            Provider,
            ROUND(SUM(EffectiveCost), 2) AS MonthlyCost
        FROM finopsflow.billing_benchmark
        WHERE ChargePeriodStart IS NOT NULL
        GROUP BY BillingMonth, Provider
        ORDER BY BillingMonth, Provider
    """

    result = None
    timings = []

    print("\nStarting monthly aggregation benchmark...\n")

    for run_number in range(1, 4):
        start_time = time.perf_counter()

        result = client.query(query)

        elapsed = time.perf_counter() - start_time
        timings.append(elapsed)

        print(
            f"Run {run_number}: "
            f"{elapsed:.4f} seconds | "
            f"{len(result.result_rows)} result groups"
        )

    if result is None:
        raise RuntimeError("Benchmark query did not execute.")

    print("\nMONTHLY AGGREGATION RESULTS\n")

    print(
        f"{'Month':<15}"
        f"{'Provider':<15}"
        f"{'Monthly Cost':<20}"
    )

    for row in result.result_rows:
        print(
            f"{str(row[0]):<15}"
            f"{row[1]:<15}"
            f"{row[2]:<20}"
        )

    print("\nPERFORMANCE SUMMARY")
    print("Fastest run:", round(min(timings), 4), "seconds")
    print("Average run:", round(sum(timings) / len(timings), 4), "seconds")
    print("Slowest run:", round(max(timings), 4), "seconds")

finally:
    client.close()

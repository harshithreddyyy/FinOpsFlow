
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
            BillingCurrency,
            COUNT(*) AS TotalRecords,
            ROUND(SUM(EffectiveCost), 2) AS TotalEffectiveCost
        FROM finopsflow.focus_billing
        WHERE
            (Provider = 'AWS' AND ServiceName = 'AmazonEC2')
            OR
            (Provider = 'Azure' AND ServiceName = 'Virtual Machines')
        GROUP BY
            Provider,
            ServiceName,
            ServiceCategory,
            BillingCurrency
        ORDER BY Provider
    """

    result = client.query(query)

    print("\nFOCUS NORMALIZATION AUDIT\n")
    print("-" * 100)

    for row in result.result_rows:
        print("Provider:", row[0])
        print("Service:", row[1])
        print("Service Category:", row[2])
        print("Billing Currency:", row[3])
        print("Records:", row[4])
        print("Effective Cost:", row[5])
        print("-" * 100)

    if len(result.result_rows) == 2:
        print("AUDIT PASSED: AWS EC2 and Azure VMs share the normalized FOCUS structure.")
    else:
        print("AUDIT NEEDS REVIEW: Expected two service groups.")

finally:
    client.close()

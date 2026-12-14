
import duckdb

db_path = "../data/finopsflow.duckdb"

c = duckdb.connect(db_path, read_only=True)

print("\n========== SERVICE CATEGORY COST ANALYTICS ==========")

query = """
SELECT
    ProviderName,
    ServiceCategory,
    BillingCurrency,
    TotalRecords,
    TotalBilledCost,
    TotalEffectiveCost,
    AverageRecordCost
FROM agg_service_category_cost
ORDER BY ProviderName, TotalEffectiveCost DESC
"""

result = c.execute(query).fetchdf()
print(result.to_string(index=False))

print("\n========== SERVICE CATEGORY SUMMARY ==========")

summary = c.execute("""
SELECT
    COUNT(*) AS TotalGroups,
    SUM(TotalRecords) AS TotalBillingRecords,
    ROUND(SUM(TotalEffectiveCost), 2) AS TotalCloudCost
FROM agg_service_category_cost
""").fetchdf()

print(summary.to_string(index=False))

c.close()

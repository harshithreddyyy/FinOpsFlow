
import duckdb
from pathlib import Path

# Project paths
PROJECT_DIR = Path(__file__).resolve().parent.parent
PARQUET_DIR = PROJECT_DIR / "data" / "parquet"

aws_file = PARQUET_DIR / "aws_billing.parquet"
azure_file = PARQUET_DIR / "azure_billing.parquet"

# Connect to DuckDB
con = duckdb.connect()

# Combine AWS and Azure Parquet data
query = """
    SELECT
        'AWS' AS ProviderName,
        "lineItem/UnblendedCost" AS BilledCost
    FROM read_parquet(?)

    UNION ALL

    SELECT
        'AZURE' AS ProviderName,
        "CostInBillingCurrency" AS BilledCost
    FROM read_parquet(?)
"""

result = con.execute(query, [
    str(aws_file),
    str(azure_file)
]).df()

# Provider-wise cost summary
summary = result.groupby("ProviderName").agg(
    TotalRecords=("BilledCost", "count"),
    TotalCost=("BilledCost", "sum")
).reset_index()

print("\nPARQUET PROVIDER COST SUMMARY")
print(summary.to_string(index=False))

print("\nTOTAL RECORDS:", len(result))

con.close()

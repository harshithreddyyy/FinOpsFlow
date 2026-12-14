
import duckdb

connection = duckdb.connect()

result = connection.execute("""
    DESCRIBE
    SELECT *
    FROM read_parquet('data/parquet/focus_billing.parquet')
""").fetchdf()

print("\nFOCUS PARQUET COLUMN DETAILS\n")
print(result.to_string(index=False))

connection.close()

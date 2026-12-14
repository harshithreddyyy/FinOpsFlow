import duckdb
from pathlib import Path

# Project paths
PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data"
OUTPUT_DIR = DATA_DIR / "parquet"

# Create output folder
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Connect to existing DuckDB database
DB_PATH = DATA_DIR / "finopsflow.duckdb"
connection = duckdb.connect(str(DB_PATH), read_only=True)

# Export AWS billing data
connection.execute(f"""
    COPY (
        SELECT * FROM aws_billing
    )
    TO '{(OUTPUT_DIR / "aws_billing.parquet").as_posix()}'
    (FORMAT PARQUET);
""")

# Export Azure billing data
connection.execute(f"""
    COPY (
        SELECT * FROM azure_billing
    )
    TO '{(OUTPUT_DIR / "azure_billing.parquet").as_posix()}'
    (FORMAT PARQUET);
""")

connection.close()

print("Parquet export completed successfully!")
print(f"Output folder: {OUTPUT_DIR}")
print("Created: aws_billing.parquet")
print("Created: azure_billing.parquet")

"""
FinOpsFlow - DuckDB Analytical Database

Loads AWS and Azure Parquet billing files
into a persistent DuckDB database.
"""

from pathlib import Path
import duckdb


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent

PARQUET_DIR = PROJECT_ROOT / "data" / "processed"
DATABASE_DIR = PROJECT_ROOT / "data"
DATABASE_PATH = DATABASE_DIR / "finopsflow.duckdb"


def fetch_scalar(connection, query):
    """Safely retrieve one value from a SQL query."""

    row = connection.execute(query).fetchone()

    if row is None:
        raise RuntimeError("Database query returned no result.")

    value = row[0]

    if value is None:
        return 0

    return value


def main():

    print("=" * 55)
    print("       FINOPSFLOW DUCKDB ENGINE")
    print("=" * 55)

    aws_file = PARQUET_DIR / "aws_billing.parquet"
    azure_file = PARQUET_DIR / "azure_billing.parquet"

    # Check input files
    for file in [aws_file, azure_file]:
        if not file.exists():
            raise FileNotFoundError(
                f"Required Parquet file missing: {file}"
            )

    DATABASE_DIR.mkdir(parents=True, exist_ok=True)

    connection = duckdb.connect(str(DATABASE_PATH))

    try:

        print("\nConnecting to DuckDB...")

        # Load AWS billing data
        connection.execute(
            """
            CREATE OR REPLACE TABLE aws_billing AS
            SELECT *
            FROM read_parquet(?)
            """,
            [str(aws_file)]
        )

        print("AWS billing table created successfully.")

        # Load Azure billing data
        connection.execute(
            """
            CREATE OR REPLACE TABLE azure_billing AS
            SELECT *
            FROM read_parquet(?)
            """,
            [str(azure_file)]
        )

        print("Azure billing table created successfully.")

        # Count records
        aws_count = fetch_scalar(
            connection,
            "SELECT COUNT(*) FROM aws_billing"
        )

        azure_count = fetch_scalar(
            connection,
            "SELECT COUNT(*) FROM azure_billing"
        )

        # Calculate AWS total cost
        aws_cost = fetch_scalar(
            connection,
            """
            SELECT ROUND(
                SUM(TRY_CAST(
                    "lineItem/UnblendedCost" AS DOUBLE
                )), 2
            )
            FROM aws_billing
            """
        )

        # Calculate Azure total cost
        azure_cost = fetch_scalar(
            connection,
            """
            SELECT ROUND(
                SUM(TRY_CAST(
                    CostInBillingCurrency AS DOUBLE
                )), 2
            )
            FROM azure_billing
            """
        )

        # Database summary
        print("\n" + "=" * 55)
        print("             DATABASE SUMMARY")
        print("=" * 55)

        print(f"AWS records: {aws_count:,}")
        print(f"Azure records: {azure_count:,}")

        print(f"\nAWS total cost: ${aws_cost:,.2f}")
        print(f"Azure total cost: ${azure_cost:,.2f}")

        print(
            f"\nTotal billing records: "
            f"{aws_count + azure_count:,}"
        )

        # Show available tables
        tables = connection.execute(
            "SHOW TABLES"
        ).fetchall()

        print("\nAvailable database tables:")

        for table in tables:
            print(f"- {table[0]}")

        print("\nDatabase location:")
        print(DATABASE_PATH)

        print("\nDuckDB setup completed successfully!")

    finally:
        connection.close()


if __name__ == "__main__":
    main()

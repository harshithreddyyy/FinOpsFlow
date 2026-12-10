
"""
FinOpsFlow - Cloud Spending SQL Analytics Engine

Analyzes AWS and Azure cloud billing data
using DuckDB SQL queries.
"""

from pathlib import Path
import duckdb


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATABASE_PATH = PROJECT_ROOT / "data" / "finopsflow.duckdb"


def display_results(title, rows):

    print("\n" + "=" * 65)
    print(title)
    print("=" * 65)

    if not rows:
        print("No records found.")
        return

    for row in rows:
        print(" | ".join(str(value) for value in row))


def main():

    print("=" * 65)
    print("       FINOPSFLOW CLOUD SPENDING ANALYTICS")
    print("=" * 65)

    if not DATABASE_PATH.exists():
        raise FileNotFoundError(
            "DuckDB database not found. Run load_to_duckdb.py first."
        )

    connection = duckdb.connect(str(DATABASE_PATH))

    try:

        # 1. Overall cloud spending
        overall = connection.execute("""
            SELECT
                'AWS' AS provider,
                ROUND(
                    SUM(TRY_CAST(
                        "lineItem/UnblendedCost" AS DOUBLE
                    )), 2
                ) AS total_spend
            FROM aws_billing

            UNION ALL

            SELECT
                'Azure',
                ROUND(
                    SUM(TRY_CAST(
                        CostInBillingCurrency AS DOUBLE
                    )), 2
                )
            FROM azure_billing
        """).fetchall()

        display_results("1. TOTAL CLOUD SPENDING (USD)", overall)

        # 2. AWS spending by service
        aws_services = connection.execute("""
            SELECT
                "product/ProductName",
                ROUND(
                    SUM(TRY_CAST(
                        "lineItem/UnblendedCost" AS DOUBLE
                    )), 2
                ) AS total_cost
            FROM aws_billing
            GROUP BY 1
            ORDER BY total_cost DESC
            LIMIT 10
        """).fetchall()

        display_results("2. AWS SPENDING BY SERVICE", aws_services)

        # 3. Azure spending by service
        azure_services = connection.execute("""
            SELECT
                ProductName,
                ROUND(
                    SUM(TRY_CAST(
                        CostInBillingCurrency AS DOUBLE
                    )), 2
                ) AS total_cost
            FROM azure_billing
            GROUP BY ProductName
            ORDER BY total_cost DESC
            LIMIT 10
        """).fetchall()

        display_results("3. AZURE SPENDING BY SERVICE", azure_services)

        # 4. AWS spending by region
        aws_regions = connection.execute("""
            SELECT
                "product/region",
                ROUND(
                    SUM(TRY_CAST(
                        "lineItem/UnblendedCost" AS DOUBLE
                    )), 2
                ) AS total_cost
            FROM aws_billing
            GROUP BY 1
            ORDER BY total_cost DESC
        """).fetchall()

        display_results("4. AWS SPENDING BY REGION", aws_regions)

        # 5. Azure spending by region
        azure_regions = connection.execute("""
            SELECT
                Region,
                ROUND(
                    SUM(TRY_CAST(
                        CostInBillingCurrency AS DOUBLE
                    )), 2
                ) AS total_cost
            FROM azure_billing
            GROUP BY Region
            ORDER BY total_cost DESC
        """).fetchall()

        display_results("5. AZURE SPENDING BY REGION", azure_regions)

        # 6. Daily AWS expenditure
        aws_daily = connection.execute("""
            SELECT
                CAST(
                    "lineItem/UsageStartDate" AS DATE
                ) AS usage_date,
                ROUND(
                    SUM(TRY_CAST(
                        "lineItem/UnblendedCost" AS DOUBLE
                    )), 2
                ) AS daily_cost
            FROM aws_billing
            GROUP BY 1
            ORDER BY 1 DESC
            LIMIT 10
        """).fetchall()

        display_results("6. AWS DAILY SPENDING (LATEST 10 DAYS)", aws_daily)

        # 7. Daily Azure expenditure
        azure_daily = connection.execute("""
            SELECT
                CAST(Date AS DATE) AS usage_date,
                ROUND(
                    SUM(TRY_CAST(
                        CostInBillingCurrency AS DOUBLE
                    )), 2
                ) AS daily_cost
            FROM azure_billing
            GROUP BY 1
            ORDER BY 1 DESC
            LIMIT 10
        """).fetchall()

        display_results("7. AZURE DAILY SPENDING (LATEST 10 DAYS)", azure_daily)

        print("\n" + "=" * 65)
        print("FINOPSFLOW SQL ANALYTICS COMPLETED SUCCESSFULLY!")
        print("=" * 65)

    finally:
        connection.close()


if __name__ == "__main__":
    main()


"""
FinOpsFlow - Mock Cloud Billing Data Generator

Generates AWS CUR-style and Azure Cost Management-style
billing datasets for development and testing.

These are synthetic datasets, not actual provider exports.
"""

import argparse
import csv
import random
from datetime import date, timedelta
from pathlib import Path
from decimal import Decimal


PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"

random.seed(42)

AWS_SERVICES = {
    "AmazonEC2": ["Compute", "Storage"],
    "AmazonRDS": ["Database"],
    "AmazonS3": ["Storage"],
    "AWSLambda": ["Serverless"],
    "AmazonEKS": ["Containers"],
}

AZURE_SERVICES = {
    "Virtual Machines": ["Compute", "Storage"],
    "Azure SQL Database": ["Database"],
    "Blob Storage": ["Storage"],
    "Azure Functions": ["Serverless"],
    "Azure Kubernetes Service": ["Containers"],
}

REGIONS = [
    "ap-south-1",
    "us-east-1",
    "eu-west-1",
    "centralindia",
    "eastus",
    "westeurope",
]


def random_date():
    """Generate a date within the last 90 days."""
    days_ago = random.randint(0, 89)
    return date.today() - timedelta(days=days_ago)


def random_cost():
    """Generate a realistic synthetic cloud charge."""
    return Decimal(str(round(random.uniform(0.10, 250.00), 4)))


def generate_aws_data(row_count):
    """Generate AWS CUR-style billing records."""

    output_file = RAW_DATA_DIR / "aws_cur_mock.csv"

    columns = [
        "bill/PayerAccountId",
        "lineItem/UsageAccountId",
        "lineItem/UsageStartDate",
        "lineItem/UsageEndDate",
        "lineItem/ProductCode",
        "product/ProductName",
        "product/region",
        "lineItem/UsageType",
        "lineItem/UsageAmount",
        "lineItem/UnblendedRate",
        "lineItem/UnblendedCost",
        "lineItem/CurrencyCode",
        "lineItem/ResourceId",
        "lineItem/LineItemType",
    ]

    with open(output_file, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=columns)
        writer.writeheader()

        for index in range(row_count):
            service = random.choice(list(AWS_SERVICES))
            category = random.choice(AWS_SERVICES[service])
            cost = random_cost()
            usage = round(random.uniform(1, 500), 3)
            start = random_date()

            writer.writerow({
                "bill/PayerAccountId": "123456789012",
                "lineItem/UsageAccountId": "123456789012",
                "lineItem/UsageStartDate": start.isoformat(),
                "lineItem/UsageEndDate": (
                    start + timedelta(days=1)
                ).isoformat(),
                "lineItem/ProductCode": service,
                "product/ProductName": service,
                "product/region": random.choice(REGIONS[:3]),
                "lineItem/UsageType": category,
                "lineItem/UsageAmount": usage,
                "lineItem/UnblendedRate": round(float(cost) / usage, 6),
                "lineItem/UnblendedCost": str(cost),
                "lineItem/CurrencyCode": "USD",
                "lineItem/ResourceId": f"aws-resource-{index + 1:07d}",
                "lineItem/LineItemType": "Usage",
            })

    print(f"AWS dataset created: {output_file}")
    print(f"AWS records generated: {row_count:,}")


def generate_azure_data(row_count):
    """Generate Azure Cost Management-style billing records."""

    output_file = RAW_DATA_DIR / "azure_billing_mock.csv"

    columns = [
        "BillingAccountId",
        "SubscriptionId",
        "InvoiceSection",
        "ResourceGroup",
        "ResourceId",
        "Date",
        "ProductName",
        "MeterCategory",
        "MeterSubCategory",
        "Quantity",
        "UnitOfMeasure",
        "CostInBillingCurrency",
        "BillingCurrencyCode",
        "PricingModel",
        "ChargeType",
        "Region",
    ]

    with open(output_file, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=columns)
        writer.writeheader()

        for index in range(row_count):
            service = random.choice(list(AZURE_SERVICES))
            category = random.choice(AZURE_SERVICES[service])
            cost = random_cost()
            usage = round(random.uniform(1, 500), 3)
            usage_date = random_date()

            writer.writerow({
                "BillingAccountId": "AZ-BILL-001",
                "SubscriptionId": "AZ-SUB-001",
                "InvoiceSection": "Production",
                "ResourceGroup": "finops-production",
                "ResourceId": f"azure-resource-{index + 1:07d}",
                "Date": usage_date.isoformat(),
                "ProductName": service,
                "MeterCategory": category,
                "MeterSubCategory": "Standard",
                "Quantity": usage,
                "UnitOfMeasure": "Hours",
                "CostInBillingCurrency": str(cost),
                "BillingCurrencyCode": "USD",
                "PricingModel": "OnDemand",
                "ChargeType": "Usage",
                "Region": random.choice(REGIONS[3:]),
            })

    print(f"Azure dataset created: {output_file}")
    print(f"Azure records generated: {row_count:,}")


def main():
    parser = argparse.ArgumentParser(
        description="Generate FinOpsFlow mock cloud billing data"
    )

    parser.add_argument(
        "--rows",
        type=int,
        default=10000,
        help="Number of records per cloud provider (default: 10000)",
    )

    args = parser.parse_args()

    if args.rows <= 0:
        parser.error("--rows must be greater than zero")

    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)

    print("\n====================================")
    print("       FINOPSFLOW DATA GENERATOR")
    print("====================================\n")

    generate_aws_data(args.rows)
    generate_azure_data(args.rows)

    print("\nBilling data generation completed!")
    print(f"Total records: {args.rows * 2:,}")
    print(f"Output directory: {RAW_DATA_DIR}")


if __name__ == "__main__":
    main()

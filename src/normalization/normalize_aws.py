
from pathlib import Path

import pandas as pd

from focus_schema import FOCUS_COLUMNS


PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = PROJECT_ROOT / "data" / "processed" / "aws_billing.parquet"
OUTPUT_FILE = PROJECT_ROOT / "data" / "processed" / "aws_focus.parquet"


def normalize_aws():
    print("=" * 55)
    print("FINOPSFLOW - AWS BILLING NORMALIZATION")
    print("=" * 55)

    df = pd.read_parquet(INPUT_FILE)

    normalized = pd.DataFrame(index=df.index)

    normalized["BillingAccountId"] = df["bill/PayerAccountId"]
    normalized["BillingCurrency"] = df["lineItem/CurrencyCode"]

    normalized["BillingPeriodStart"] = pd.to_datetime(
        df["lineItem/UsageStartDate"], utc=True, errors="coerce"
    )
    normalized["BillingPeriodEnd"] = pd.to_datetime(
        df["lineItem/UsageEndDate"], utc=True, errors="coerce"
    )

    normalized["ChargeCategory"] = "Usage"
    normalized["ChargeClass"] = "Regular"
    normalized["ChargeDescription"] = df["lineItem/UsageType"]

    normalized["ChargePeriodStart"] = pd.to_datetime(
        df["lineItem/UsageStartDate"], utc=True, errors="coerce"
    )
    normalized["ChargePeriodEnd"] = pd.to_datetime(
        df["lineItem/UsageEndDate"], utc=True, errors="coerce"
    )

    normalized["ConsumedQuantity"] = pd.to_numeric(
        df["lineItem/UsageAmount"], errors="coerce"
    )
    normalized["ConsumedUnit"] = "UsageUnit"

    # Demo assumption: no discount or commitment allocation.
    normalized["BilledCost"] = pd.to_numeric(
        df["lineItem/UnblendedCost"], errors="coerce"
    )
    normalized["EffectiveCost"] = normalized["BilledCost"]

    normalized["Provider"] = "AWS"
    normalized["Publisher"] = "Amazon Web Services"
    normalized["RegionId"] = df["product/region"]
    normalized["ResourceId"] = df["lineItem/ResourceId"]

    # Normalize AWS services into common categories.
    service_categories = {
        "AmazonEC2": "Compute",
        "AWSLambda": "Serverless",
        "AmazonEKS": "Containers",
        "AmazonRDS": "Database",
        "AmazonS3": "Storage",
    }

    normalized["ServiceName"] = df["product/ProductName"].astype(str)

    normalized["ServiceCategory"] = (
        normalized["ServiceName"]
        .map(service_categories)
        .fillna("Other")
    )

    normalized["SubAccountId"] = df["lineItem/UsageAccountId"]

    normalized = normalized[FOCUS_COLUMNS]

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    normalized.to_parquet(OUTPUT_FILE, index=False)

    print(f"\nInput records: {len(df):,}")
    print(f"Output records: {len(normalized):,}")
    print("\nService category breakdown:")
    print(normalized["ServiceCategory"].value_counts().to_string())

    print(f"\nSaved to: {OUTPUT_FILE}")
    print("\nAWS normalization completed successfully!")


if __name__ == "__main__":
    normalize_aws()

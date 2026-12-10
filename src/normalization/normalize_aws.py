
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

    # Demo assumption: the mock data has no discount or commitment allocation.
    # Therefore, EffectiveCost is set equal to BilledCost for this project demo.
    normalized["BilledCost"] = pd.to_numeric(
        df["lineItem/UnblendedCost"], errors="coerce"
    )
    normalized["EffectiveCost"] = normalized["BilledCost"]

    normalized["Provider"] = "AWS"
    normalized["Publisher"] = "Amazon Web Services"
    normalized["RegionId"] = df["product/region"]
    normalized["ResourceId"] = df["lineItem/ResourceId"]
    normalized["ServiceCategory"] = "Cloud"
    normalized["ServiceName"] = df["product/ProductName"]
    normalized["SubAccountId"] = df["lineItem/UsageAccountId"]

    normalized = normalized[FOCUS_COLUMNS]

    normalized.to_parquet(OUTPUT_FILE, index=False)

    print(f"\nInput records: {len(df):,}")
    print(f"Output records: {len(normalized):,}")
    print(f"Output columns: {len(normalized.columns)}")
    print(f"\nSaved to: {OUTPUT_FILE}")
    print("\nAWS normalization completed successfully!")


if __name__ == "__main__":
    normalize_aws()

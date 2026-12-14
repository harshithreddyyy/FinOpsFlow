
from pathlib import Path

import pandas as pd

from focus_schema import FOCUS_COLUMNS


PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = PROJECT_ROOT / "data" / "processed" / "azure_billing.parquet"
OUTPUT_FILE = PROJECT_ROOT / "data" / "processed" / "azure_focus.parquet"


def normalize_azure():
    print("=" * 55)
    print("FINOPSFLOW - AZURE BILLING NORMALIZATION")
    print("=" * 55)

    df = pd.read_parquet(INPUT_FILE)

    normalized = pd.DataFrame(index=df.index)

    normalized["BillingAccountId"] = df["BillingAccountId"]
    normalized["BillingCurrency"] = df["BillingCurrencyCode"]

    normalized["BillingPeriodStart"] = pd.to_datetime(
        df["Date"], utc=True, errors="coerce"
    )
    normalized["BillingPeriodEnd"] = (
        normalized["BillingPeriodStart"] + pd.Timedelta(days=1)
    )

    normalized["ChargeCategory"] = "Usage"
    normalized["ChargeClass"] = "Regular"
    normalized["ChargeDescription"] = df["MeterSubCategory"]

    normalized["ChargePeriodStart"] = pd.to_datetime(
        df["Date"], utc=True, errors="coerce"
    )
    normalized["ChargePeriodEnd"] = (
        normalized["ChargePeriodStart"] + pd.Timedelta(days=1)
    )

    normalized["ConsumedQuantity"] = pd.to_numeric(
        df["Quantity"], errors="coerce"
    )
    normalized["ConsumedUnit"] = df["UnitOfMeasure"]

    # Demo assumption: no discount or commitment allocation.
    normalized["BilledCost"] = pd.to_numeric(
        df["CostInBillingCurrency"], errors="coerce"
    )
    normalized["EffectiveCost"] = normalized["BilledCost"]

    normalized["Provider"] = "Azure"
    normalized["Publisher"] = "Microsoft"
    normalized["RegionId"] = df["Region"]
    normalized["ResourceId"] = df["ResourceId"]

    # Normalize Azure products into common categories.
    service_categories = {
        "Virtual Machines": "Compute",
        "Blob Storage": "Storage",
        "Azure Kubernetes Service": "Containers",
        "Azure SQL Database": "Database",
        "Azure Functions": "Serverless",
    }

    normalized["ServiceName"] = df["ProductName"].astype(str)

    normalized["ServiceCategory"] = (
        normalized["ServiceName"]
        .map(service_categories)
        .fillna("Other")
    )

    normalized["SubAccountId"] = df["SubscriptionId"]

    normalized = normalized[FOCUS_COLUMNS]

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    normalized.to_parquet(OUTPUT_FILE, index=False)

    print(f"\nInput records: {len(df):,}")
    print(f"Output records: {len(normalized):,}")
    print("\nService category breakdown:")
    print(normalized["ServiceCategory"].value_counts().to_string())

    print(f"\nSaved to: {OUTPUT_FILE}")
    print("\nAzure normalization completed successfully!")


if __name__ == "__main__":
    normalize_azure()

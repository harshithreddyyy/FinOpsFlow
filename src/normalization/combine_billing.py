
from pathlib import Path

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from focus_schema import FOCUS_COLUMNS


PROJECT_ROOT = Path(__file__).resolve().parents[2]

AWS_FILE = PROJECT_ROOT / "data" / "processed" / "aws_focus.parquet"
AZURE_FILE = PROJECT_ROOT / "data" / "processed" / "azure_focus.parquet"

OUTPUT_FILE = (
    PROJECT_ROOT / "data" / "processed" / "unified_billing.parquet"
)

STRING_COLUMNS = [
    "BillingAccountId",
    "BillingCurrency",
    "ChargeCategory",
    "ChargeClass",
    "ChargeDescription",
    "ConsumedUnit",
    "Provider",
    "Publisher",
    "RegionId",
    "ResourceId",
    "ServiceCategory",
    "ServiceName",
    "SubAccountId",
]

DATETIME_COLUMNS = [
    "BillingPeriodStart",
    "BillingPeriodEnd",
    "ChargePeriodStart",
    "ChargePeriodEnd",
]

NUMERIC_COLUMNS = [
    "ConsumedQuantity",
    "EffectiveCost",
    "BilledCost",
]


def standardize_types(df):
    """Apply consistent Arrow-compatible types to every column."""

    df = df.copy()

    for column in STRING_COLUMNS:
        df[column] = df[column].astype("string")

    for column in DATETIME_COLUMNS:
        df[column] = pd.to_datetime(
            df[column],
            errors="coerce",
            utc=True
        )

    for column in NUMERIC_COLUMNS:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        ).astype("float64")

    return df[FOCUS_COLUMNS]


def combine_billing():
    print("=" * 60)
    print("FINOPSFLOW - UNIFIED CLOUD BILLING")
    print("=" * 60)

    # Check input files
    if not AWS_FILE.exists():
        raise FileNotFoundError(f"AWS file not found: {AWS_FILE}")

    if not AZURE_FILE.exists():
        raise FileNotFoundError(f"Azure file not found: {AZURE_FILE}")

    # Read normalized provider datasets
    aws_df = pd.read_parquet(AWS_FILE)
    azure_df = pd.read_parquet(AZURE_FILE)

    print(f"\nAWS records: {len(aws_df):,}")
    print(f"Azure records: {len(azure_df):,}")

    # Standardize both datasets independently
    aws_df = standardize_types(aws_df)
    azure_df = standardize_types(azure_df)

    # Combine records
    unified_df = pd.concat(
        [aws_df, azure_df],
        ignore_index=True
    )

    # Explicitly create Arrow arrays with fixed data types
    arrays = []

    for column in FOCUS_COLUMNS:
        if column in STRING_COLUMNS:
            arrow_array = pa.array(
                unified_df[column].tolist(),
                type=pa.string(),
                from_pandas=True
            )

        elif column in DATETIME_COLUMNS:
            arrow_array = pa.array(
                unified_df[column],
                type=pa.timestamp("ns", tz="UTC"),
                from_pandas=True
            )

        else:
            arrow_array = pa.array(
                unified_df[column],
                type=pa.float64(),
                from_pandas=True
            )

        arrays.append(arrow_array)

    arrow_table = pa.Table.from_arrays(
        arrays,
        names=FOCUS_COLUMNS
    )

    # Save unified Parquet dataset
    pq.write_table(
        arrow_table,
        OUTPUT_FILE,
        compression="snappy"
    )

    # Verify saved file
    verification_df = pd.read_parquet(OUTPUT_FILE)

    print("\nProvider record counts:")
    print(
        verification_df["Provider"]
        .value_counts()
        .to_string()
    )

    print(f"\nTotal records: {len(verification_df):,}")
    print(f"Total columns: {len(verification_df.columns)}")
    print(f"Parquet file size: {OUTPUT_FILE.stat().st_size:,} bytes")
    print(f"\nSaved to: {OUTPUT_FILE}")

    print("\nAWS + Azure combination completed successfully!")


if __name__ == "__main__":
    combine_billing()

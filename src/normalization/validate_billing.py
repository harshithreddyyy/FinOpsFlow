
from pathlib import Path
import json

import numpy as np
import pandas as pd

from focus_schema import (
    FOCUS_COLUMNS,
    REQUIRED_COLUMNS,
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = (
    PROJECT_ROOT / "data" / "processed" / "unified_billing.parquet"
)

REPORT_FILE = (
    PROJECT_ROOT / "outputs" / "validation_report.json"
)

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


def validate_billing():
    print("=" * 60)
    print("FINOPSFLOW - DATA QUALITY VALIDATION")
    print("=" * 60)

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Unified billing file not found: {INPUT_FILE}"
        )

    df = pd.read_parquet(INPUT_FILE)

    # Check schema
    missing_columns = [
        col for col in FOCUS_COLUMNS if col not in df.columns
    ]
    extra_columns = [
        col for col in df.columns if col not in FOCUS_COLUMNS
    ]

    # Check required fields
    required_nulls = {
        col: int(df[col].isna().sum())
        for col in REQUIRED_COLUMNS
        if col in df.columns
    }

    missing_required_values = sum(required_nulls.values())

    # Check provider values
    provider_counts = (
        df["Provider"].value_counts(dropna=False).to_dict()
        if "Provider" in df.columns else {}
    )

    allowed_providers = {"AWS", "Azure"}

    invalid_provider_count = (
        int((~df["Provider"].isin(allowed_providers)).sum())
        if "Provider" in df.columns else len(df)
    )

    # Check date values
    invalid_dates = {}

    for col in DATETIME_COLUMNS:
        if col in df.columns:
            parsed = pd.to_datetime(
                df[col], errors="coerce", utc=True
            )
            invalid_dates[col] = int(parsed.isna().sum())

    # Check numeric values
    invalid_numeric = {}
    negative_cost_counts = {}

    for col in NUMERIC_COLUMNS:
        if col in df.columns:
            values = pd.to_numeric(df[col], errors="coerce")

            invalid_numeric[col] = int(
                (values.isna() | ~np.isfinite(values)).sum()
            )

            if col in ["EffectiveCost", "BilledCost"]:
                negative_cost_counts[col] = int(
                    (values < 0).sum()
                )

    # Check charge period order
    invalid_periods = 0

    if (
        "ChargePeriodStart" in df.columns
        and "ChargePeriodEnd" in df.columns
    ):
        starts = pd.to_datetime(
            df["ChargePeriodStart"], utc=True, errors="coerce"
        )
        ends = pd.to_datetime(
            df["ChargePeriodEnd"], utc=True, errors="coerce"
        )

        invalid_periods = int((ends <= starts).sum())

    # Overall result
    schema_valid = (
        len(missing_columns) == 0
        and len(extra_columns) == 0
    )

    required_valid = missing_required_values == 0
    providers_valid = invalid_provider_count == 0
    dates_valid = all(v == 0 for v in invalid_dates.values())
    numeric_valid = all(v == 0 for v in invalid_numeric.values())

    validation_passed = all([
        schema_valid,
        required_valid,
        providers_valid,
        dates_valid,
        numeric_valid,
        invalid_periods == 0,
    ])

    report = {
        "project": "FinOpsFlow",
        "validation_status": (
            "PASS" if validation_passed else "REVIEW"
        ),
        "total_records": int(len(df)),
        "total_columns": int(len(df.columns)),
        "schema_valid": schema_valid,
        "missing_columns": missing_columns,
        "extra_columns": extra_columns,
        "required_field_nulls": required_nulls,
        "missing_required_values": missing_required_values,
        "provider_counts": {
            str(k): int(v) for k, v in provider_counts.items()
        },
        "invalid_provider_count": invalid_provider_count,
        "invalid_dates": invalid_dates,
        "invalid_numeric_values": invalid_numeric,
        "negative_cost_counts": negative_cost_counts,
        "invalid_charge_periods": invalid_periods,
    }

    REPORT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with open(REPORT_FILE, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print(f"\nTotal records: {len(df):,}")
    print(f"Total columns: {len(df.columns)}")
    print(f"\nProvider counts:\n{df['Provider'].value_counts()}")

    print(f"\nMissing required values: {missing_required_values}")
    print(f"Invalid providers: {invalid_provider_count}")
    print(f"Invalid charge periods: {invalid_periods}")

    print("\nInvalid date values:")
    for col, count in invalid_dates.items():
        print(f"{col}: {count}")

    print("\nInvalid numeric values:")
    for col, count in invalid_numeric.items():
        print(f"{col}: {count}")

    print("\nNegative cost values (reported, not automatically rejected):")
    for col, count in negative_cost_counts.items():
        print(f"{col}: {count}")

    print(f"\nValidation status: {report['validation_status']}")
    print(f"Report saved to: {REPORT_FILE}")


if __name__ == "__main__":
    validate_billing()

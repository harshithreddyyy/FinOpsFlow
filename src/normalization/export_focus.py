
from pathlib import Path
import json

import pandas as pd

from focus_schema import FOCUS_COLUMNS


PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = (
    PROJECT_ROOT / "data" / "processed" / "unified_billing.parquet"
)

OUTPUT_FILE = (
    PROJECT_ROOT / "data" / "parquet" / "focus_billing.parquet"
)

SUMMARY_FILE = (
    PROJECT_ROOT / "outputs" / "focus_export_summary.json"
)


def export_focus():
    print("=" * 60)
    print("FINOPSFLOW - FINAL FOCUS DATASET EXPORT")
    print("=" * 60)

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Input dataset not found: {INPUT_FILE}"
        )

    df = pd.read_parquet(INPUT_FILE)

    # Confirm all expected columns exist.
    missing_columns = [
        col for col in FOCUS_COLUMNS if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required schema columns: {missing_columns}"
        )

    # Keep the exact common schema and column order.
    df = df[FOCUS_COLUMNS]

    # Create destination folders if necessary.
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY_FILE.parent.mkdir(parents=True, exist_ok=True)

    # Export compressed Parquet.
    df.to_parquet(
        OUTPUT_FILE,
        engine="pyarrow",
        compression="snappy",
        index=False
    )

    # Read the exported file again to verify it.
    exported_df = pd.read_parquet(OUTPUT_FILE)

    if len(exported_df) != len(df):
        raise RuntimeError("Export record count verification failed.")

    if list(exported_df.columns) != FOCUS_COLUMNS:
        raise RuntimeError("Export schema verification failed.")

    provider_counts = {
        str(provider): int(count)
        for provider, count in
        exported_df["Provider"].value_counts().items()
    }

    summary = {
        "project": "FinOpsFlow",
        "schema_scope": "Project-specific FOCUS-aligned subset",
        "record_count": int(len(exported_df)),
        "column_count": int(len(exported_df.columns)),
        "columns": list(exported_df.columns),
        "provider_counts": provider_counts,
        "file_format": "Parquet",
        "compression": "Snappy",
        "export_verified": True,
        "output_file": str(OUTPUT_FILE),
        "file_size_bytes": int(OUTPUT_FILE.stat().st_size),
    }

    with open(SUMMARY_FILE, "w", encoding="utf-8") as file:
        json.dump(summary, file, indent=4)

    print(f"\nTotal records: {len(exported_df):,}")
    print(f"Total columns: {len(exported_df.columns)}")

    print("\nProvider breakdown:")
    for provider, count in provider_counts.items():
        print(f"{provider}: {count:,}")

    print(f"\nFile size: {OUTPUT_FILE.stat().st_size:,} bytes")
    print(f"\nFinal dataset: {OUTPUT_FILE}")
    print(f"Export report: {SUMMARY_FILE}")

    print("\nFinal export verification: PASSED")
    print("\nFOCUS dataset export completed successfully!")


if __name__ == "__main__":
    export_focus()

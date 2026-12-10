
"""
FinOpsFlow - Billing Data Ingestion Engine

Reads AWS and Azure mock billing CSV files
and converts them into Parquet files in batches.
"""

from pathlib import Path

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq


# Project directory
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Input directory
RAW_DIR = PROJECT_ROOT / "data" / "raw"

# Output directory
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"


# Provider input and output definitions
BILLING_FILES = {
    "AWS": {
        "input": "aws_cur_mock.csv",
        "output": "aws_billing.parquet",
    },
    "Azure": {
        "input": "azure_billing_mock.csv",
        "output": "azure_billing.parquet",
    },
}


def ingest_provider(provider, input_file, output_file):
    """Read CSV billing data in batches and write Parquet."""

    source = RAW_DIR / input_file
    destination = PROCESSED_DIR / output_file

    print(f"\nProcessing {provider} billing data...")
    print("-" * 45)

    if not source.exists():
        raise FileNotFoundError(
            f"Billing file not found: {source}"
        )

    total_records = 0
    writer = None

    try:
        # Read CSV in batches of 100,000 rows
        chunks = pd.read_csv(
            source,
            chunksize=100_000
        )

        for batch_number, chunk in enumerate(chunks, start=1):

            if chunk.empty:
                continue

            # Convert Pandas DataFrame into Arrow Table
            arrow_table = pa.Table.from_pandas(
                chunk,
                preserve_index=False
            )

            # Create Parquet writer on first batch
            if writer is None:
                writer = pq.ParquetWriter(
                    destination,
                    arrow_table.schema,
                    compression="snappy"
                )

            # Write current batch
            writer.write_table(arrow_table)

            total_records += len(chunk)

            print(
                f"Batch {batch_number}: "
                f"{len(chunk):,} records processed"
            )

    finally:
        if writer is not None:
            writer.close()

    if total_records == 0:
        raise ValueError(
            f"No billing records found in {source.name}"
        )

    file_size_mb = destination.stat().st_size / (1024 * 1024)

    print(f"\nProvider: {provider}")
    print(f"Total records: {total_records:,}")
    print(f"Output file: {destination}")
    print(f"Parquet size: {file_size_mb:.2f} MB")
    print("Status: SUCCESS")

    return total_records


def main():

    print("=" * 55)
    print("       FINOPSFLOW BILLING INGESTION ENGINE")
    print("=" * 55)

    PROCESSED_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    results = {}

    for provider, config in BILLING_FILES.items():

        count = ingest_provider(
            provider,
            config["input"],
            config["output"]
        )

        results[provider] = count

    print("\n" + "=" * 55)
    print("             INGESTION SUMMARY")
    print("=" * 55)

    for provider, count in results.items():
        print(f"{provider}: {count:,} records")

    print(f"TOTAL: {sum(results.values()):,} records")
    print("\nAll billing files ingested successfully!")


if __name__ == "__main__":
    main()

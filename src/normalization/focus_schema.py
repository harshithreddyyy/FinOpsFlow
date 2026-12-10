
"""
FinOpsFlow - FOCUS Common Schema

Defines the common billing structure used to
standardize AWS and Azure cloud cost records.

This is the project's initial FOCUS-aligned
implementation schema, not a declaration of
complete FOCUS 1.0 conformance.
"""

from typing import Final


FOCUS_VERSION: Final[str] = "1.0"

PROJECT_SCHEMA_VERSION: Final[str] = "1.0.0"


# Common output columns
FOCUS_COLUMNS: Final[list[str]] = [
    "BillingAccountId",
    "BillingCurrency",
    "BillingPeriodStart",
    "BillingPeriodEnd",
    "ChargeCategory",
    "ChargeClass",
    "ChargeDescription",
    "ChargePeriodStart",
    "ChargePeriodEnd",
    "ConsumedQuantity",
    "ConsumedUnit",
    "EffectiveCost",
    "BilledCost",
    "Provider",
    "Publisher",
    "RegionId",
    "ResourceId",
    "ServiceCategory",
    "ServiceName",
    "SubAccountId",
]


# Expected data types
FOCUS_DTYPES: Final[dict[str, str]] = {
    "BillingAccountId": "string",
    "BillingCurrency": "string",
    "BillingPeriodStart": "datetime64[ns, UTC]",
    "BillingPeriodEnd": "datetime64[ns, UTC]",
    "ChargeCategory": "string",
    "ChargeClass": "string",
    "ChargeDescription": "string",
    "ChargePeriodStart": "datetime64[ns, UTC]",
    "ChargePeriodEnd": "datetime64[ns, UTC]",
    "ConsumedQuantity": "float64",
    "ConsumedUnit": "string",
    "EffectiveCost": "float64",
    "BilledCost": "float64",
    "Provider": "string",
    "Publisher": "string",
    "RegionId": "string",
    "ResourceId": "string",
    "ServiceCategory": "string",
    "ServiceName": "string",
    "SubAccountId": "string",
}


# Fields that must not be missing in our mock records
REQUIRED_COLUMNS: Final[list[str]] = [
    "BillingAccountId",
    "BillingCurrency",
    "ChargeCategory",
    "ChargePeriodStart",
    "ChargePeriodEnd",
    "BilledCost",
    "EffectiveCost",
    "Provider",
    "ServiceName",
]


def validate_schema_columns(columns):
    """
    Check whether a dataset contains all
    columns defined in our common schema.
    """

    missing_columns = [
        column
        for column in FOCUS_COLUMNS
        if column not in columns
    ]

    extra_columns = [
        column
        for column in columns
        if column not in FOCUS_COLUMNS
    ]

    return {
        "valid": len(missing_columns) == 0,
        "missing_columns": missing_columns,
        "extra_columns": extra_columns,
    }


def get_schema_summary():
    """Return information about the common schema."""

    return {
        "focus_version": FOCUS_VERSION,
        "project_schema_version": PROJECT_SCHEMA_VERSION,
        "total_columns": len(FOCUS_COLUMNS),
        "required_columns": len(REQUIRED_COLUMNS),
        "columns": FOCUS_COLUMNS,
    }


if __name__ == "__main__":

    print("=" * 55)
    print("       FINOPSFLOW FOCUS SCHEMA")
    print("=" * 55)

    summary = get_schema_summary()

    print(f"\nFOCUS target version: {summary['focus_version']}")
    print(
        f"Project schema version: "
        f"{summary['project_schema_version']}"
    )

    print(f"\nTotal schema columns: {summary['total_columns']}")

    print("\nStandardized columns:")

    for index, column in enumerate(FOCUS_COLUMNS, start=1):
        print(f"{index:02d}. {column}")

    print("\nRequired fields:")

    for column in REQUIRED_COLUMNS:
        print(f"- {column}")

    print("\nFOCUS common schema initialized successfully!")

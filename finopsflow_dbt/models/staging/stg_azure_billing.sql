
{{ config(materialized='view') }}

SELECT
    'AZURE' AS cloud_provider,

    CAST("BillingAccountId" AS VARCHAR) AS billing_account_id,
    CAST("SubscriptionId" AS VARCHAR) AS account_id,

    TRY_CAST("Date" AS TIMESTAMP) AS usage_start_date,
    TRY_CAST("Date" AS TIMESTAMP) AS usage_end_date,

    CAST("MeterCategory" AS VARCHAR) AS service_code,
    CAST("ProductName" AS VARCHAR) AS service_name,
    CAST("Region" AS VARCHAR) AS region,

    CAST("MeterSubCategory" AS VARCHAR) AS usage_type,
    CAST("Quantity" AS DOUBLE) AS quantity,

    CAST(NULL AS DOUBLE) AS unit_rate,
    CAST("CostInBillingCurrency" AS DOUBLE) AS cost,

    CAST("BillingCurrencyCode" AS VARCHAR) AS currency,
    CAST("ResourceId" AS VARCHAR) AS resource_id,
    CAST("ChargeType" AS VARCHAR) AS charge_type,

    CAST("PricingModel" AS VARCHAR) AS pricing_model

FROM {{ source('finops', 'azure_billing') }}

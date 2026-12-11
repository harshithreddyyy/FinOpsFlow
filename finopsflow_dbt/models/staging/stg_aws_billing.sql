
{{ config(materialized='view') }}

SELECT
    'AWS' AS cloud_provider,

    CAST("bill/PayerAccountId" AS VARCHAR) AS billing_account_id,
    CAST("lineItem/UsageAccountId" AS VARCHAR) AS account_id,

    TRY_CAST("lineItem/UsageStartDate" AS TIMESTAMP) AS usage_start_date,
    TRY_CAST("lineItem/UsageEndDate" AS TIMESTAMP) AS usage_end_date,

    CAST("lineItem/ProductCode" AS VARCHAR) AS service_code,
    CAST("product/ProductName" AS VARCHAR) AS service_name,
    CAST("product/region" AS VARCHAR) AS region,

    CAST("lineItem/UsageType" AS VARCHAR) AS usage_type,
    CAST("lineItem/UsageAmount" AS DOUBLE) AS quantity,
    CAST("lineItem/UnblendedRate" AS DOUBLE) AS unit_rate,
    CAST("lineItem/UnblendedCost" AS DOUBLE) AS cost,

    CAST("lineItem/CurrencyCode" AS VARCHAR) AS currency,
    CAST("lineItem/ResourceId" AS VARCHAR) AS resource_id,
    CAST("lineItem/LineItemType" AS VARCHAR) AS charge_type,

    CAST(NULL AS VARCHAR) AS pricing_model

FROM {{ source('finops', 'aws_billing') }}

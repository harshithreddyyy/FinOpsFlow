
{{ config(materialized='table') }}

WITH aws AS (

    SELECT
        cloud_provider AS "ProviderName",
        billing_account_id AS "BillingAccountId",
        account_id AS "SubAccountId",
        usage_start_date AS "ChargePeriodStart",
        usage_end_date AS "ChargePeriodEnd",
        service_name AS "ServiceName",
        CASE
            WHEN service_name ILIKE '%EC2%' THEN 'Compute'
            WHEN service_name ILIKE '%RDS%' THEN 'Database'
            WHEN service_name ILIKE '%S3%' THEN 'Storage'
            WHEN service_name ILIKE '%Lambda%' THEN 'Serverless'
            WHEN service_name ILIKE '%EKS%' THEN 'Containers'
            ELSE 'Other'
        END AS "ServiceCategory",
        region AS "RegionName",
        resource_id AS "ResourceId",
        cost AS "BilledCost",
        cost AS "EffectiveCost",
        currency AS "BillingCurrency",
        quantity AS "UsageQuantity",
        unit_rate AS "UsageUnitPrice",
        charge_type AS "ChargeType",
        pricing_model AS "PricingModel"
    FROM {{ ref('stg_aws_billing') }}

),

azure AS (

    SELECT
        cloud_provider AS "ProviderName",
        billing_account_id AS "BillingAccountId",
        account_id AS "SubAccountId",
        usage_start_date AS "ChargePeriodStart",
        usage_end_date AS "ChargePeriodEnd",
        service_name AS "ServiceName",
        CASE
            WHEN service_name ILIKE '%Virtual Machine%' THEN 'Compute'
            WHEN service_name ILIKE '%SQL%' THEN 'Database'
            WHEN service_name ILIKE '%Storage%' THEN 'Storage'
            WHEN service_name ILIKE '%Kubernetes%' THEN 'Containers'
            WHEN service_name ILIKE '%Functions%' THEN 'Serverless'
            ELSE 'Other'
        END AS "ServiceCategory",
        region AS "RegionName",
        resource_id AS "ResourceId",
        cost AS "BilledCost",
        cost AS "EffectiveCost",
        currency AS "BillingCurrency",
        quantity AS "UsageQuantity",
        unit_rate AS "UsageUnitPrice",
        charge_type AS "ChargeType",
        pricing_model AS "PricingModel"
    FROM {{ ref('stg_azure_billing') }}

)

SELECT * FROM aws

UNION ALL

SELECT * FROM azure


{{ config(materialized='table') }}

SELECT
    CAST(ChargePeriodStart AS DATE) AS UsageDate,
    ProviderName,
    ServiceCategory,
    BillingCurrency,

    COUNT(*) AS TotalRecords,

    ROUND(SUM(BilledCost), 2) AS TotalBilledCost,

    ROUND(SUM(EffectiveCost), 2) AS TotalEffectiveCost,

    ROUND(SUM(UsageQuantity), 2) AS TotalUsageQuantity

FROM {{ ref('fct_focus_billing') }}

GROUP BY
    CAST(ChargePeriodStart AS DATE),
    ProviderName,
    ServiceCategory,
    BillingCurrency

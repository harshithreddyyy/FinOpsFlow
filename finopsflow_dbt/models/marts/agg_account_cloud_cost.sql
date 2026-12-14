
{{ config(materialized='table') }}

SELECT
    ProviderName,
    BillingAccountId,
    SubAccountId,
    BillingCurrency,

    COUNT(*) AS TotalRecords,

    ROUND(SUM(BilledCost), 2) AS TotalBilledCost,

    ROUND(SUM(EffectiveCost), 2) AS TotalEffectiveCost,

    COUNT(DISTINCT ServiceCategory) AS TotalServiceCategories

FROM {{ ref('fct_focus_billing') }}

GROUP BY
    ProviderName,
    BillingAccountId,
    SubAccountId,
    BillingCurrency


{{ config(materialized='table') }}

SELECT
    ProviderName,
    ServiceCategory,
    BillingCurrency,

    COUNT(*) AS TotalRecords,

    ROUND(SUM(BilledCost), 2) AS TotalBilledCost,

    ROUND(SUM(EffectiveCost), 2) AS TotalEffectiveCost,

    ROUND(AVG(EffectiveCost), 2) AS AverageRecordCost

FROM {{ ref('fct_focus_billing') }}

GROUP BY
    ProviderName,
    ServiceCategory,
    BillingCurrency

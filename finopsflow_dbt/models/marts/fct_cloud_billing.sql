
{{ config(materialized='table') }}

SELECT *
FROM {{ ref('stg_aws_billing') }}

UNION ALL

SELECT *
FROM {{ ref('stg_azure_billing') }}

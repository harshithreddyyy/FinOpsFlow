
WITH daily_cloud_cost AS (

    SELECT
        CAST(ChargePeriodStart AS DATE) AS Date,
        SUM(EffectiveCost) AS TotalCloudCost
    FROM {{ ref('fct_focus_billing') }}
    GROUP BY 1

),

daily_users AS (

    SELECT
        CAST(Date AS DATE) AS Date,
        ActiveUsers
    FROM read_csv_auto(
        'C:/Users/jaleh/FinOpsFlow/data/processed/daily_active_users.csv',
        header = true
    )

)

SELECT
    c.Date,
    ROUND(c.TotalCloudCost, 2) AS TotalCloudCost,
    u.ActiveUsers,
    ROUND(
        c.TotalCloudCost / NULLIF(u.ActiveUsers, 0),
        2
    ) AS CostPerActiveUser

FROM daily_cloud_cost c
INNER JOIN daily_users u
    ON c.Date = u.Date
ORDER BY c.Date

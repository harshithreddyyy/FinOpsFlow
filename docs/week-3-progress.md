\# FinOpsFlow – Week 3 Progress Report



\## Project: Cloud Cost Intelligence \& Unit Economics Engine



\### 1. Objective

The objective of Week 3 was to implement cloud unit economics by combining cloud billing data with daily active user (DAU) metrics.



\### 2. Work Completed



\- Generated a synthetic 90-day Daily Active Users dataset.

\- Integrated DAU data with normalized cloud billing data.

\- Developed the dbt model `agg\_unit\_economics`.

\- Calculated daily cloud cost per active user.

\- Integrated unit economics metrics into the Streamlit dashboard.

\- Added daily usage and cost-per-user visualizations.



\### 3. Results



| Metric | Result |

|---|---:|

| Dataset duration | 90 days |

| Average Daily Active Users | 984 |

| Average Daily Cost per Active User | $28.11 |

| dbt aggregation output | 90 daily records |



\### 4. Dashboard Features



\- Average cloud cost per active user.

\- Daily cost-per-user trend.

\- Daily active user trend.

\- Cloud spending and usage analysis.



\### 5. Tools Used



Python, Pandas, DuckDB, dbt, SQL, Streamlit and Plotly.



\### 6. Outcome



Successfully implemented and tested the unit economics aggregation pipeline and integrated its output into the FinOpsFlow dashboard.



\### 7. Limitations



The DAU dataset is synthetic and is used for project demonstration. The results do not represent actual customer usage or production billing telemetry.



\*\*Status:\*\* Week 3 Completed.


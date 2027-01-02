\# FinOpsFlow – Week 4 Progress Report



\## Project: Cloud Cost Intelligence \& Unit Economics Engine



\### 1. Objective

The objective of Week 4 was to implement cloud cost anomaly detection, automated alerts, and cost-flow visualization.



\### 2. Work Completed



\- Implemented Isolation Forest anomaly detection using Scikit-learn.

\- Analyzed 90 days of daily cloud-cost data.

\- Identified unusual cloud spending patterns.

\- Integrated Discord webhook notifications.

\- Successfully delivered 5 Discord alerts.

\- Developed a Sankey diagram to visualize cloud cost distribution.

\- Integrated anomaly detection and cost-flow visualizations into the Streamlit dashboard.



\### 3. Results



| Metric | Result |

|---|---:|

| Days analyzed | 90 |

| Normal records | 85 |

| Detected anomalies | 5 |

| Discord alerts delivered | 5 |

| Alert delivery failures | 0 |



\### 4. Technologies Used



Python, Scikit-learn, Pandas, DuckDB, Streamlit, Plotly and Discord Webhooks.



\### 5. Key Features



\- Statistical cloud-cost anomaly detection.

\- Discord notifications for detected anomalies.

\- Sankey visualization of total cloud cost by provider and service category.

\- Integrated cloud cost monitoring dashboard.



\### 6. Outcome



Successfully implemented the anomaly detection and notification pipeline and integrated the results into the FinOpsFlow dashboard.



\### 7. Limitations



Detected anomalies are statistical outliers and are not confirmed billing errors. The current alert script can resend alerts when executed again; deduplication and scheduled execution are future improvements.



\*\*Status:\*\* Week 4 Completed.


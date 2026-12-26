
import duckdb
import pandas as pd
from pathlib import Path
from sklearn.ensemble import IsolationForest

# Project paths
ROOT = Path(__file__).resolve().parents[2]

DB_PATH = ROOT / "data" / "finopsflow.duckdb"
OUTPUT_PATH = ROOT / "data" / "processed" / "cloud_cost_anomalies.csv"

print("\n====================================")
print(" FINOPSFLOW - CLOUD ANOMALY DETECTOR")
print("====================================\n")

# Step 1: Connect to DuckDB
con = duckdb.connect(str(DB_PATH), read_only=True)

# Step 2: Get daily cloud spending
query = """
SELECT
    CAST(ChargePeriodStart AS DATE) AS Date,
    ROUND(SUM(EffectiveCost), 2) AS DailyCloudCost
FROM fct_focus_billing
GROUP BY 1
ORDER BY 1
"""

df = con.execute(query).fetchdf()
con.close()

if len(df) < 10:
    raise ValueError("Not enough daily records for anomaly detection.")

print("Total daily records:", len(df))

# Step 3: Prepare data for machine learning
df["DailyCloudCost"] = pd.to_numeric(
    df["DailyCloudCost"], errors="coerce"
)

df = df.dropna(subset=["DailyCloudCost"]).copy()

# Step 4: Train Isolation Forest
model = IsolationForest(
    contamination=0.05,
    random_state=42
)

df["Prediction"] = model.fit_predict(
    df[["DailyCloudCost"]]
)

# Step 5: Identify unusual spending
df["AnomalyStatus"] = df["Prediction"].map({
    1: "Normal",
    -1: "Anomaly"
})

anomalies = df[df["AnomalyStatus"] == "Anomaly"]

# Step 6: Save results
OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(OUTPUT_PATH, index=False)

# Step 7: Display results
print("\nANOMALY DETECTION RESULTS")
print("-------------------------")
print("Total days analyzed:", len(df))
print("Normal days:", (df["AnomalyStatus"] == "Normal").sum())
print("Anomalies detected:", len(anomalies))

if not anomalies.empty:
    print("\nUnusual Cloud Spending:")
    print(anomalies[["Date", "DailyCloudCost", "AnomalyStatus"]].to_string(index=False))
else:
    print("\nNo unusual spending detected.")

print("\nResults saved to:")
print(OUTPUT_PATH)

print("\nAnomaly detection completed successfully!")

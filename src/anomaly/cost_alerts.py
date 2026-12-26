
import os
import requests
import pandas as pd
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv

# Project paths
ROOT = Path(__file__).resolve().parents[2]

ANOMALY_FILE = ROOT / "data" / "processed" / "cloud_cost_anomalies.csv"
ALERT_FILE = ROOT / "data" / "processed" / "cloud_cost_alerts.csv"

# Load private Discord webhook URL
load_dotenv(ROOT / ".env")
DISCORD_WEBHOOK_URL = os.getenv("DISCORD_WEBHOOK_URL")

# Check input file
if not ANOMALY_FILE.exists():
    raise FileNotFoundError(f"Anomaly file not found: {ANOMALY_FILE}")

# Read anomaly data
df = pd.read_csv(ANOMALY_FILE)

# Keep only detected anomalies
alerts = df[df["AnomalyStatus"] == "Anomaly"].copy()

if alerts.empty:
    print("No anomalies detected. No Discord alerts needed.")
    raise SystemExit(0)

# Prepare alert information
alerts["AlertLevel"] = "WARNING"

alerts["AlertMessage"] = alerts.apply(
    lambda row: (
        f"Unusual cloud spending detected: "
        f"${row['DailyCloudCost']:,.2f} on {row['Date']}"
    ),
    axis=1
)

alerts["AlertGeneratedAt"] = datetime.now().strftime(
    "%Y-%m-%d %H:%M:%S"
)

# Save CSV report
alerts.to_csv(ALERT_FILE, index=False)

print(f"Alert report saved: {ALERT_FILE}")
print(f"Total anomalies: {len(alerts)}")

# Check Discord configuration
if not DISCORD_WEBHOOK_URL:
    print("DISCORD_WEBHOOK_URL missing from .env")
    print("CSV report saved, but Discord alerts were not sent.")
    raise SystemExit(1)

# Send each alert to Discord
successful = 0
failed = 0

for _, row in alerts.iterrows():

    message = (
        "⚠️ **FinOpsFlow Cloud Cost Alert**\n"
        f"**Date:** {row['Date']}\n"
        f"**Daily Cloud Cost:** ${row['DailyCloudCost']:,.2f}\n"
        f"**Alert Level:** {row['AlertLevel']}\n"
        f"**Message:** {row['AlertMessage']}"
    )

    try:
        response = requests.post(
            DISCORD_WEBHOOK_URL,
            json={"content": message},
            timeout=15
        )

        if response.status_code in (200, 204):
            successful += 1
            print(f"Discord alert sent for {row['Date']}")
        else:
            failed += 1
            print(
                f"Discord error for {row['Date']}: "
                f"HTTP {response.status_code}"
            )

    except requests.RequestException as error:
        failed += 1
        print(f"Could not send alert: {error}")

print("\n========== ALERT SUMMARY ==========")
print(f"Total alerts: {len(alerts)}")
print(f"Successfully sent: {successful}")
print(f"Failed: {failed}")
print("FinOpsFlow alert process completed.")

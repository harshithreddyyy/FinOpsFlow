
import pandas as pd
import math
from pathlib import Path

# Match the billing date range
dates = pd.date_range(
    start="2026-09-12",
    end="2026-12-10",
    freq="D"
)

records = []

for i, date in enumerate(dates):
    # Sample synthetic user data with gradual growth
    users = 850 + (i * 3) + int(40 * math.sin(i / 7))

    records.append({
        "Date": date.strftime("%Y-%m-%d"),
        "ActiveUsers": users
    })

df = pd.DataFrame(records)

output_path = Path("data/processed/daily_active_users.csv")
output_path.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(output_path, index=False)

print("DAU dataset created successfully!")
print("Total days:", len(df))
print(df.head())
print(df.tail())

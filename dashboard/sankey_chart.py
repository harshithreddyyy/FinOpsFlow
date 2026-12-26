
import duckdb
import pandas as pd
import plotly.graph_objects as go
from pathlib import Path

# ==========================================
# 1. DATABASE CONNECTION
# ==========================================

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "data" / "finopsflow.duckdb"

con = duckdb.connect(str(DB_PATH), read_only=True)

# ==========================================
# 2. LOAD BILLING DATA
# ==========================================

df = con.execute("""
    SELECT
        ProviderName,
        ServiceCategory,
        EffectiveCost
    FROM fct_focus_billing
""").df()

con.close()

# ==========================================
# 3. PREPARE DATA
# ==========================================

df["EffectiveCost"] = pd.to_numeric(
    df["EffectiveCost"],
    errors="coerce"
).fillna(0)

df = df.dropna(
    subset=["ProviderName", "ServiceCategory"]
)

# ==========================================
# 4. CALCULATE COST FLOW
# ==========================================

provider_summary = (
    df.groupby("ProviderName")["EffectiveCost"]
    .sum()
)

service_summary = (
    df.groupby(
        ["ProviderName", "ServiceCategory"],
        as_index=False
    )["EffectiveCost"]
    .sum()
)

providers = provider_summary.index.tolist()

services = sorted(
    df["ServiceCategory"].unique().tolist()
)

# ==========================================
# 5. CREATE SANKEY NODES
# ==========================================

labels = (
    ["Total Cloud Cost"]
    + [f"Provider: {p}" for p in providers]
    + [f"Service: {s}" for s in services]
)

provider_nodes = {
    provider: index + 1
    for index, provider in enumerate(providers)
}

service_nodes = {
    service: index + 1 + len(providers)
    for index, service in enumerate(services)
}

# ==========================================
# 6. CREATE SANKEY LINKS
# ==========================================

sources = []
targets = []
values = []

# Total Cost -> Providers

for provider in providers:

    cost = float(provider_summary.loc[provider])

    sources.append(0)
    targets.append(provider_nodes[provider])
    values.append(cost)

# Providers -> Services

for _, row in service_summary.iterrows():

    provider = str(row["ProviderName"])
    service = str(row["ServiceCategory"])
    cost = float(row["EffectiveCost"])

    sources.append(provider_nodes[provider])
    targets.append(service_nodes[service])
    values.append(cost)

# ==========================================
# 7. BUILD SANKEY DIAGRAM
# ==========================================

fig = go.Figure(
    data=[
        go.Sankey(
            node=dict(
                pad=25,
                thickness=22,
                label=labels
            ),
            link=dict(
                source=sources,
                target=targets,
                value=values
            )
        )
    ]
)

fig.update_layout(
    title="FinOpsFlow - Cloud Cost Flow",
    template="plotly_dark",
    height=650,
    font_size=13
)

# ==========================================
# 8. DISPLAY CHART
# ==========================================

fig.show()

print("Sankey chart generated successfully!")
print("Total Cloud Cost: $", round(sum(values[:len(providers)]), 2))
print("Providers:", providers)
print("Service Categories:", services)

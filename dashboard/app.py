
import streamlit as st
import duckdb
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="FinOpsFlow | Cloud Intelligence",
    page_icon="☁️",
    layout="wide"
)

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "data" / "finopsflow.duckdb"

# ==========================================
# 2. CUSTOM STYLE
# ==========================================

st.markdown("""
<style>
.stApp {
    background-color: #0b1120;
    color: #e2e8f0;
}
[data-testid="stMetric"] {
    background-color: #151f33;
    border: 1px solid #263750;
    padding: 18px;
    border-radius: 12px;
}
h1, h2, h3 {
    color: #38bdf8;
}
</style>
""", unsafe_allow_html=True)

# ==========================================
# 3. HEADER
# ==========================================

st.title("☁️ FinOpsFlow")
st.caption("CLOUD COST INTELLIGENCE & UNIT ECONOMICS ENGINE")

try:

    if not DB_PATH.exists():
        st.error(f"Database not found: {DB_PATH}")
        st.stop()

    con = duckdb.connect(str(DB_PATH), read_only=True)

    # ==========================================
    # 4. FIND BILLING TABLE
    # ==========================================

    tables = con.execute("SHOW TABLES").df()
    available_tables = tables["name"].tolist()

    preferred_tables = [
        "fct_focus_billing",
        "fct_cloud_billing",
        "aws_billing"
    ]

    source_table = next(
        (t for t in preferred_tables if t in available_tables),
        None
    )

    if source_table is None:
        st.error("No billing table found in DuckDB.")
        con.close()
        st.stop()

    df = con.execute(
        f'SELECT * FROM "{source_table}"'
    ).df()

    if df.empty:
        st.warning("The billing table is empty.")
        con.close()
        st.stop()

    # ==========================================
    # 5. DETECT COLUMNS
    # ==========================================

    columns = {
        col.lower(): col for col in df.columns
    }

    cost_col = next(
        (columns[c] for c in [
            "effectivecost", "cost", "billedcost"
        ] if c in columns),
        None
    )

    provider_col = next(
        (columns[c] for c in [
            "providername", "provider", "cloud"
        ] if c in columns),
        None
    )

    service_col = next(
        (columns[c] for c in [
            "servicecategory", "service_category",
            "servicecategoryname"
        ] if c in columns),
        None
    )

    date_col = next(
        (columns[c] for c in [
            "chargeperiodstart", "billingperiodstart",
            "usage_date", "date", "billingdate"
        ] if c in columns),
        None
    )

    if cost_col is None:
        st.error("Could not find a billing cost column.")
        con.close()
        st.stop()

    df[cost_col] = pd.to_numeric(
        df[cost_col], errors="coerce"
    ).fillna(0)

    if date_col:
        df[date_col] = pd.to_datetime(
            df[date_col], errors="coerce"
        )

    # ==========================================
    # 6. SIDEBAR FILTERS
    # ==========================================

    st.sidebar.title("Dashboard Filters")

    filtered_df = df.copy()

    if provider_col:
        providers = sorted(
            df[provider_col].dropna().unique().tolist()
        )

        selected_providers = st.sidebar.multiselect(
            "Cloud Provider",
            providers,
            default=providers
        )

        filtered_df = filtered_df[
            filtered_df[provider_col].isin(selected_providers)
        ]

    if service_col:
        services = sorted(
            df[service_col].dropna().unique().tolist()
        )

        selected_services = st.sidebar.multiselect(
            "Service Category",
            services,
            default=services
        )

        filtered_df = filtered_df[
            filtered_df[service_col].isin(selected_services)
        ]

    # ==========================================
    # 7. CLOUD COST OVERVIEW
    # ==========================================

    st.header("📊 Cloud Cost Overview")

    total_cost = filtered_df[cost_col].sum()
    total_records = len(filtered_df)

    avg_cost = total_cost / total_records if total_records else 0

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Cloud Cost", f"${total_cost:,.2f}")
    col2.metric("Billing Records", f"{total_records:,}")
    col3.metric("Average Cost / Record", f"${avg_cost:,.2f}")

    # ==========================================
    # 8. PROVIDER ANALYSIS
    # ==========================================

    if provider_col:

        st.markdown("---")
        st.header("☁️ Cloud Provider Analysis")

        provider_summary = (
            filtered_df.groupby(provider_col, as_index=False)
            .agg(TotalCost=(cost_col, "sum"))
        )

        fig_provider = px.pie(
            provider_summary,
            names=provider_col,
            values="TotalCost",
            hole=0.45,
            title="AWS vs Azure Cost"
        )

        fig_provider.update_layout(template="plotly_dark")

        st.plotly_chart(fig_provider, use_container_width=True)

    # ==========================================
    # 9. SERVICE CATEGORY ANALYSIS
    # ==========================================

    if service_col:

        st.markdown("---")
        st.header("📦 Service Category Analysis")

        service_summary = (
            filtered_df.groupby(service_col, as_index=False)
            .agg(TotalCost=(cost_col, "sum"))
            .sort_values("TotalCost", ascending=False)
        )

        fig_service = px.bar(
            service_summary,
            x=service_col,
            y="TotalCost",
            title="Cloud Cost by Service Category"
        )

        fig_service.update_layout(template="plotly_dark")

        st.plotly_chart(fig_service, use_container_width=True)

    # ==========================================
    # 10. SPENDING TREND
    # ==========================================

    if date_col:

        st.markdown("---")
        st.header("📈 Cloud Spending Trend")

        trend_df = filtered_df.dropna(
            subset=[date_col]
        ).copy()

        trend_df["BillingDate"] = trend_df[date_col].dt.date

        daily_summary = (
            trend_df.groupby("BillingDate", as_index=False)
            .agg(TotalCost=(cost_col, "sum"))
        )

        fig_trend = px.line(
            daily_summary,
            x="BillingDate",
            y="TotalCost",
            markers=True,
            title="Daily Cloud Spending"
        )

        fig_trend.update_layout(template="plotly_dark")

        st.plotly_chart(fig_trend, use_container_width=True)

    # ==========================================
    # 11. PROVIDER COST SUMMARY
    # ==========================================

    st.markdown("---")

    if provider_col:

        st.subheader("📋 Provider Cost Summary")

        summary = (
            filtered_df.groupby(provider_col, as_index=False)
            .agg(
                TotalCost=(cost_col, "sum"),
                RecordCount=(cost_col, "count")
            )
        )

        st.dataframe(
            summary,
            use_container_width=True,
            hide_index=True
        )

    # ==========================================
    # 12. UNIT ECONOMICS
    # ==========================================

    st.markdown("---")
    st.header("💰 Unit Economics")

    try:

        unit_economics = con.execute("""
            SELECT
                Date,
                TotalCloudCost,
                ActiveUsers,
                CostPerActiveUser
            FROM agg_unit_economics
            ORDER BY Date
        """).df()

        if not unit_economics.empty:

            unit_economics["Date"] = pd.to_datetime(
                unit_economics["Date"]
            )

            avg_cost_user = unit_economics[
                "CostPerActiveUser"
            ].mean()

            avg_users = unit_economics[
                "ActiveUsers"
            ].mean()

            col1, col2 = st.columns(2)

            col1.metric(
                "Average Cost per Active User",
                f"${avg_cost_user:.2f}"
            )

            col2.metric(
                "Average Daily Active Users",
                f"{avg_users:,.0f}"
            )

            st.subheader("Daily Cost per Active User")

            fig_unit = px.line(
                unit_economics,
                x="Date",
                y="CostPerActiveUser",
                markers=True,
                title="Daily Cloud Cost per Active User"
            )

            fig_unit.update_layout(template="plotly_dark")

            st.plotly_chart(fig_unit, use_container_width=True)

            st.subheader("Daily Active Users")

            fig_users = px.line(
                unit_economics,
                x="Date",
                y="ActiveUsers",
                markers=True,
                title="Daily Active User Trend"
            )

            fig_users.update_layout(template="plotly_dark")

            st.plotly_chart(fig_users, use_container_width=True)

            st.subheader("Unit Economics Data")

            st.dataframe(
                unit_economics,
                use_container_width=True,
                hide_index=True
            )

        else:
            st.warning("No Unit Economics records found.")

    except Exception as e:
        st.warning(f"Unit Economics could not be loaded: {e}")

    # ==========================================
    # 13. SANKEY COST FLOW DIAGRAM
    # ==========================================

    st.markdown("---")
    st.header("🌊 Cloud Cost Flow – Sankey Diagram")

    if provider_col and service_col:

        provider_flow = (
            filtered_df.groupby(provider_col)[cost_col].sum()
        )

        service_flow = (
            filtered_df.groupby(
                [provider_col, service_col]
            )[cost_col]
            .sum()
            .reset_index()
        )

        providers_list = provider_flow.index.tolist()

        services_list = sorted(
            service_flow[service_col].dropna().unique().tolist()
        )

        labels = (
            ["Total Cloud Cost"]
            + [f"Provider: {p}" for p in providers_list]
            + [f"Service: {s}" for s in services_list]
        )

        provider_nodes = {
            p: i + 1
            for i, p in enumerate(providers_list)
        }

        service_nodes = {
            s: i + 1 + len(providers_list)
            for i, s in enumerate(services_list)
        }

        sources = []
        targets = []
        values = []

        # Total Cost to Providers

        for provider in providers_list:

            sources.append(0)
            targets.append(provider_nodes[provider])
            values.append(float(provider_flow.loc[provider]))

        # Providers to Services

        for _, row in service_flow.iterrows():

            provider = row[provider_col]
            service = row[service_col]

            if pd.isna(service):
                continue

            sources.append(provider_nodes[provider])
            targets.append(service_nodes[service])
            values.append(float(row[cost_col]))

        fig_sankey = go.Figure(
            data=[
                go.Sankey(
                    node=dict(
                        pad=20,
                        thickness=20,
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

        fig_sankey.update_layout(
            title="Total Cloud Cost → Providers → Service Categories",
            template="plotly_dark",
            height=600,
            font_size=12
        )

        st.plotly_chart(
            fig_sankey,
            use_container_width=True
        )

        st.caption(
            "Cloud spending flow from total cost through "
            "providers into service categories."
        )

    else:
        st.warning(
            "Provider and Service Category columns are required "
            "for the Sankey chart."
        )

    # ==========================================
    # 14. BILLING RECORDS
    # ==========================================

    with st.expander("🔍 View Billing Records"):

        st.caption(f"Database table: {source_table}")

        st.dataframe(
            filtered_df,
            use_container_width=True,
            hide_index=True
        )

    # ==========================================
    # 15. FOOTER
    # ==========================================

    st.markdown("---")

    st.success("FinOpsFlow dashboard loaded successfully!")

    st.caption(
        "FinOpsFlow | Cloud Cost Intelligence | "
        "Powered by Python, DuckDB, dbt and Plotly"
    )

    con.close()

except Exception as error:

    st.error(f"Dashboard Error: {error}")

    st.info("Please share the error message so we can fix it.")

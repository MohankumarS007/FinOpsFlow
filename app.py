
from pathlib import Path

import duckdb
import pandas as pd
import streamlit as st


# --------------------------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent
DB_PATH = PROJECT_ROOT / "db" / "finopsflow.duckdb"

st.set_page_config(
    page_title="FinOpsFlow | Cloud Cost Intelligence",
    page_icon="☁️",
    layout="wide",
)

st.title("☁️ FinOpsFlow")
st.subheader("Cloud Cost Intelligence & Unit Economics Dashboard")
st.caption("AWS + Azure | FOCUS 1.0 | DuckDB | dbt")


# --------------------------------------------------
# 2. DATABASE CONNECTION
# --------------------------------------------------

@st.cache_resource
def get_connection():
    return duckdb.connect(str(DB_PATH), read_only=True)


if not DB_PATH.exists():
    st.error(f"Database not found: {DB_PATH}")
    st.stop()

con = get_connection()


# --------------------------------------------------
# 3. LOAD AVAILABLE DATE RANGE
# --------------------------------------------------

date_limits = con.execute("""
    SELECT
        MIN(billing_date),
        MAX(billing_date)
    FROM fct_daily_cloud_cost
""").fetchone()

if not date_limits or not date_limits[0]:
    st.error("No billing data found in the database.")
    st.stop()

min_date, max_date = date_limits


# --------------------------------------------------
# 4. SIDEBAR FILTERS
# --------------------------------------------------

st.sidebar.header("Dashboard Filters")

selected_dates = st.sidebar.date_input(
    "Select billing date range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)

if not isinstance(selected_dates, (tuple, list)) or len(selected_dates) != 2:
    st.info("Please select both a start date and an end date.")
    st.stop()

start_date, end_date = selected_dates

if start_date > end_date:
    st.error("Start date cannot be after end date.")
    st.stop()

business_units = con.execute("""
    SELECT DISTINCT business_unit
    FROM int_daily_business_unit_cost
    WHERE business_unit IS NOT NULL
    ORDER BY business_unit
""").fetchdf()["business_unit"].tolist()

selected_unit = st.sidebar.selectbox(
    "Business Unit",
    ["All"] + business_units,
)

st.sidebar.divider()
st.sidebar.caption("Data source: DuckDB")
st.sidebar.caption("Transformation: dbt")


# --------------------------------------------------
# 5. LOAD CLOUD SPENDING DATA
# --------------------------------------------------

provider_query = """
    SELECT
        CloudProvider,
        SUM(effective_cost) AS total_cost
    FROM fct_daily_cloud_cost
    WHERE billing_date BETWEEN ? AND ?
    GROUP BY CloudProvider
    ORDER BY total_cost DESC
"""

provider_df = con.execute(
    provider_query, [start_date, end_date]
).fetchdf()

total_spend = (
    float(provider_df["total_cost"].sum())
    if not provider_df.empty else 0.0
)


# --------------------------------------------------
# 6. DAILY CLOUD SPENDING
# --------------------------------------------------

daily_query = """
    SELECT
        billing_date,
        SUM(effective_cost) AS total_cost
    FROM fct_daily_cloud_cost
    WHERE billing_date BETWEEN ? AND ?
    GROUP BY billing_date
    ORDER BY billing_date
"""

daily_df = con.execute(
    daily_query, [start_date, end_date]
).fetchdf()


# --------------------------------------------------
# 7. BUSINESS UNIT SPENDING
# --------------------------------------------------

bu_query = """
    SELECT
        business_unit,
        SUM(total_cloud_cost) AS total_cost
    FROM int_daily_business_unit_cost
    WHERE usage_date BETWEEN ? AND ?
"""

bu_params = [start_date, end_date]

if selected_unit != "All":
    bu_query += " AND business_unit = ?"
    bu_params.append(selected_unit)

bu_query += """
    GROUP BY business_unit
    ORDER BY total_cost DESC
"""

bu_df = con.execute(bu_query, bu_params).fetchdf()

bu_total = (
    float(bu_df["total_cost"].sum())
    if not bu_df.empty else 0.0
)


# --------------------------------------------------
# 8. PREMIUM VS STANDARD USER COST
# --------------------------------------------------

user_query = """
    SELECT
        user_type,
        SUM(allocated_cloud_cost) AS allocated_cost,
        SUM(active_users) AS active_user_days,
        SUM(allocated_cloud_cost)
            / NULLIF(SUM(active_users), 0) AS weighted_cost_per_user
    FROM fct_cost_per_user
    WHERE usage_date BETWEEN ? AND ?
"""

user_params = [start_date, end_date]

if selected_unit != "All":
    user_query += " AND business_unit = ?"
    user_params.append(selected_unit)

user_query += """
    GROUP BY user_type
    ORDER BY user_type
"""

user_df = con.execute(user_query, user_params).fetchdf()


# --------------------------------------------------
# 9. DAILY COST PER USER
# --------------------------------------------------

daily_user_query = """
    SELECT
        usage_date,
        user_type,
        SUM(allocated_cloud_cost)
            / NULLIF(SUM(active_users), 0) AS cost_per_user
    FROM fct_cost_per_user
    WHERE usage_date BETWEEN ? AND ?
"""

daily_user_params = [start_date, end_date]

if selected_unit != "All":
    daily_user_query += " AND business_unit = ?"
    daily_user_params.append(selected_unit)

daily_user_query += """
    GROUP BY usage_date, user_type
    ORDER BY usage_date
"""

daily_user_df = con.execute(
    daily_user_query, daily_user_params
).fetchdf()


# --------------------------------------------------
# 10. DASHBOARD KPI CARDS
# --------------------------------------------------

st.header("Executive Overview")

premium_cost = 0.0
standard_cost = 0.0

premium_per_user = 0.0
standard_per_user = 0.0

for _, row in user_df.iterrows():
    if row["user_type"] == "Premium":
        premium_cost = float(row["allocated_cost"])
        premium_per_user = float(row["weighted_cost_per_user"] or 0)

    elif row["user_type"] == "Standard":
        standard_cost = float(row["allocated_cost"])
        standard_per_user = float(row["weighted_cost_per_user"] or 0)

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Cloud Spending",
    f"${total_spend:,.2f}",
)

col2.metric(
    "Premium User Cost",
    f"${premium_cost:,.2f}",
)

col3.metric(
    "Standard User Cost",
    f"${standard_cost:,.2f}",
)

col4.metric(
    "Business Unit Spending",
    f"${bu_total:,.2f}",
)

st.caption(
    f"Reporting period: {start_date} to {end_date} | "
    f"Business unit: {selected_unit}"
)

st.divider()


# --------------------------------------------------
# 11. AWS VS AZURE COMPARISON
# --------------------------------------------------

st.header("Cloud Provider Cost Analysis")

col1, col2 = st.columns(2)

with col1:
    st.subheader("AWS vs Azure Spending")

    if not provider_df.empty:
        chart_df = provider_df.set_index("CloudProvider")
        st.bar_chart(chart_df[["total_cost"]])
    else:
        st.info("No provider spending data available.")

with col2:
    st.subheader("Provider Cost Details")

    if not provider_df.empty:
        display_provider = provider_df.copy()
        display_provider["total_cost"] = (
            display_provider["total_cost"].map(
                lambda x: f"${x:,.2f}"
            )
        )
        st.dataframe(
            display_provider,
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.info("No provider data available.")

st.divider()


# --------------------------------------------------
# 12. DAILY CLOUD SPENDING TREND
# --------------------------------------------------

st.header("Daily Cloud Spending Trend")

if not daily_df.empty:
    daily_chart = daily_df.set_index("billing_date")
    st.line_chart(daily_chart[["total_cost"]])
else:
    st.info("No daily spending data available.")

st.divider()


# --------------------------------------------------
# 13. BUSINESS UNIT COST ANALYSIS
# --------------------------------------------------

st.header("Business Unit Cost Analysis")

if not bu_df.empty:
    st.bar_chart(
        bu_df.set_index("business_unit")[["total_cost"]]
    )

    display_bu = bu_df.copy()
    display_bu["total_cost"] = display_bu["total_cost"].map(
        lambda x: f"${x:,.2f}"
    )

    st.dataframe(
        display_bu,
        use_container_width=True,
        hide_index=True,
    )
else:
    st.info("No business unit data available.")

st.divider()


# --------------------------------------------------
# 14. PREMIUM VS STANDARD ANALYSIS
# --------------------------------------------------

st.header("User Type Cost Analysis")

col1, col2 = st.columns(2)

with col1:
    st.subheader("Allocated Cost by User Type")

    if not user_df.empty:
        st.bar_chart(
            user_df.set_index("user_type")[["allocated_cost"]]
        )
    else:
        st.info("No user cost data available.")

with col2:
    st.subheader("Weighted Cost Per Active User-Day")

    cost_summary = pd.DataFrame({
        "User Type": ["Premium", "Standard"],
        "Cost Per User-Day": [
            premium_per_user,
            standard_per_user,
        ],
    })

    st.dataframe(
        cost_summary.style.format({
            "Cost Per User-Day": "${:,.4f}"
        }),
        use_container_width=True,
        hide_index=True,
    )

st.divider()


# --------------------------------------------------
# 15. DAILY COST PER USER TREND
# --------------------------------------------------

st.header("Daily Cost Per User Trend")

if not daily_user_df.empty:
    user_chart = daily_user_df.pivot(
        index="usage_date",
        columns="user_type",
        values="cost_per_user",
    )

    st.line_chart(user_chart)
else:
    st.info("No daily user cost data available.")


# --------------------------------------------------
# 16. FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "FinOpsFlow | Cloud Cost Intelligence & Unit Economics Engine"
)

st.caption(
    "Note: Premium and Standard costs are allocated "
    "proportionally based on active-user counts. "
    "They are estimates, not directly measured cohort costs."
)

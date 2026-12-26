import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Zippto Night Owl",
    page_icon="🌙",
    layout="wide"
)

st.title("🌙 Zippto Night Owl")
st.subheader("Are late-night orders making or losing money?")

@st.cache_data
def load_data():
    return pd.read_csv(
        "data/zippto_dashboard_data.csv.gz",
        compression="gzip"
    )

df = load_data()

# Filters
st.sidebar.header("Dashboard Filters")

if "city" in df.columns:
    cities = st.sidebar.multiselect(
        "City",
        sorted(df["city"].dropna().unique()),
        default=sorted(df["city"].dropna().unique())
    )
    df = df[df["city"].isin(cities)]

if "week" in df.columns:
    weeks = st.sidebar.multiselect(
        "Week",
        sorted(df["week"].dropna().unique()),
        default=sorted(df["week"].dropna().unique())
    )
    df = df[df["week"].isin(weeks)]

if "hour_band" in df.columns:
    bands = st.sidebar.multiselect(
        "Hour Band",
        sorted(df["hour_band"].dropna().unique()),
        default=sorted(df["hour_band"].dropna().unique())
    )
    df = df[df["hour_band"].isin(bands)]

if "experiment_group" in df.columns:
    groups = st.sidebar.multiselect(
        "Experiment Group",
        sorted(df["experiment_group"].dropna().unique()),
        default=sorted(df["experiment_group"].dropna().unique())
    )
    df = df[df["experiment_group"].isin(groups)]

# KPI calculations
total_orders = df["order_id"].nunique()
net_gmv = df["net_gmv"].sum()
aov = df["gmv"].mean()
total_margin = df["contribution_margin"].sum()

night_df = df[df["hour_band"] == "Night"]

repeat_rate = (
    night_df.groupby("customer_id")["order_id"]
    .nunique().ge(2).mean() * 100
    if "customer_id" in night_df.columns and len(night_df) > 0
    else 0
)

on_time_rate = (
    df["on_time"].eq(True).mean() * 100
    if "on_time" in df.columns and len(df) > 0 else 0
)

st.header("Key Performance Indicators")

c1, c2, c3 = st.columns(3)
c1.metric("Orders Since Launch", f"{total_orders:,}")
c2.metric("Net GMV", f"₹{net_gmv:,.2f}")
c3.metric("Average Order Value", f"₹{aov:,.2f}")

c4, c5, c6 = st.columns(3)
c4.metric("Contribution Margin", f"₹{total_margin:,.2f}")
c5.metric("Night Repeat Rate", f"{repeat_rate:.2f}%")
c6.metric("On-Time Delivery Rate", f"{on_time_rate:.2f}%")

st.divider()
st.header("Performance Analysis")

if "hour_band" in df.columns and "order_id" in df.columns:
    orders = df.groupby("hour_band")["order_id"].nunique().reset_index()
    fig = px.bar(
        orders, x="hour_band", y="order_id",
        title="Orders: Night vs Day",
        labels={"order_id": "Orders", "hour_band": "Hour Band"}
    )
    st.plotly_chart(fig, use_container_width=True)

if "city" in df.columns and "contribution_margin" in df.columns:
    city_margin = df.groupby("city")["contribution_margin"].sum().reset_index()
    fig = px.bar(
        city_margin, x="contribution_margin", y="city",
        orientation="h",
        title="Contribution Margin by City"
    )
    st.plotly_chart(fig, use_container_width=True)

if "hour_band" in df.columns and "gmv" in df.columns:
    aov_data = df.groupby("hour_band")["gmv"].mean().reset_index()
    fig = px.bar(
        aov_data, x="hour_band", y="gmv",
        title="Average Order Value: Night vs Day"
    )
    st.plotly_chart(fig, use_container_width=True)

if "hour_band" in df.columns and "on_time" in df.columns:
    ontime_data = (
        df.groupby("hour_band")["on_time"]
        .apply(lambda x: x.eq(True).mean() * 100)
        .reset_index(name="on_time_rate")
    )
    fig = px.bar(
        ontime_data, x="hour_band", y="on_time_rate",
        title="On-Time Delivery Rate: Night vs Day",
        labels={"on_time_rate": "On-Time Rate (%)"}
    )
    st.plotly_chart(fig, use_container_width=True)

# City-wise Night vs Day Contribution Margin
st.subheader("City-wise Contribution Margin: Night vs Day")

city_hour_margin = (
    df.groupby(["city", "hour_band"])["contribution_margin"]
    .sum()
    .reset_index()
)

fig5 = px.bar(
    city_hour_margin,
    x="city",
    y="contribution_margin",
    color="hour_band",
    barmode="group",
    title="Contribution Margin by City: Night vs Day",
    labels={
        "city": "City",
        "contribution_margin": "Contribution Margin (₹)",
        "hour_band": "Hour Band"
    }
)

st.plotly_chart(fig5, use_container_width=True)


# Experiment Analysis
st.divider()
st.header("Free Delivery Experiment Analysis")

st.write(
    "Comparison between customers assigned to the Control "
    "and Free Delivery groups."
)

experiment_data = pd.DataFrame({
    "Metric": [
        "Conversion Rate",
        "Night Orders per Assigned User",
        "Average Order Value (₹)",
        "Contribution Margin per Assigned User (₹)"
    ],
    "Control": [
        "21.18%",
        "0.6501",
        "474.34",
        "-6.18"
    ],
    "Free Delivery": [
        "21.53%",
        "0.7467",
        "473.89",
        "-25.56"
    ]
})

st.dataframe(experiment_data, use_container_width=True, hide_index=True)

st.subheader("Key Experiment Findings")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Order Frequency Lift",
    "+14.85%"
)

col2.metric(
    "Conversion Rate Difference",
    "+0.35 percentage points"
)

col3.metric(
    "Margin Impact per User",
    "₹-19.38"
)

st.info(
    "Free delivery significantly increased order frequency, "
    "but reduced contribution margin per assigned user. "
    "Conversion rate and AOV differences were not statistically significant."
)

# NEW CHART GOES HERE

st.divider()

st.subheader("Statistical Significance of Experiment")

significance_data = pd.DataFrame({
    "Metric": [
        "Conversion Rate",
        "Order Frequency",
        "Average Order Value",
        "Contribution Margin per User"
    ],
    "P-Value": [
        "0.3773",
        "1.66e-10",
        "0.8845",
        "2.42e-252"
    ],
    "Result": [
        "Not Significant",
        "Significant",
        "Not Significant",
        "Significant"
    ]
})

st.dataframe(
    significance_data,
    use_container_width=True,
    hide_index=True
)

st.caption(
    "Significance level: 5% (p < 0.05). "
    "Statistical significance does not automatically imply business profitability."
)

st.subheader("95% Confidence Intervals")

ci_data = pd.DataFrame({
    "Metric": [
        "Conversion Rate Difference",
        "Order Frequency Difference",
        "AOV Difference (₹)",
        "Margin per User Difference (₹)"
    ],
    "Lower Bound": [
        "-0.43 percentage points",
        "0.06696",
        "-6.448",
        "-20.491"
    ],
    "Upper Bound": [
        "1.14 percentage points",
        "0.12619",
        "5.558",
        "-18.271"
    ]
})

st.dataframe(
    ci_data,
    use_container_width=True,
    hide_index=True
)

# Weekly Experiment Trends
st.divider()
st.header("Weekly Experiment Trends")

# Load complete dataset, independent of sidebar filters
weekly_df = load_data()

weekly_night = weekly_df[
    weekly_df["hour_band"] == "Night"
].copy()

weekly_summary = (
    weekly_night.groupby(["week", "experiment_group"])["order_id"]
    .nunique()
    .reset_index(name="night_orders")
)

# Original experiment assignment counts
assigned_users = {
    "control": 20902,
    "free_delivery": 21098
}

weekly_summary["assigned_users"] = (
    weekly_summary["experiment_group"].map(assigned_users)
)

weekly_summary["orders_per_assigned_user"] = (
    weekly_summary["night_orders"] /
    weekly_summary["assigned_users"]
)

fig6 = px.line(
    weekly_summary,
    x="week",
    y="orders_per_assigned_user",
    color="experiment_group",
    markers=True,
    title="Weekly Night Orders per Assigned User",
    labels={
        "week": "Week",
        "orders_per_assigned_user": "Orders per Assigned User",
        "experiment_group": "Experiment Group"
    }
)

st.plotly_chart(fig6, use_container_width=True)

# Weekly Free Delivery Lift
weekly_pivot = weekly_summary.pivot(
    index="week",
    columns="experiment_group",
    values="orders_per_assigned_user"
).reset_index()

weekly_pivot["lift_percent"] = (
    (weekly_pivot["free_delivery"] - weekly_pivot["control"])
    / weekly_pivot["control"]
) * 100

st.subheader("Weekly Free Delivery Lift (%)")

st.dataframe(
    weekly_pivot[["week", "lift_percent"]].round(2),
    use_container_width=True,
    hide_index=True
)

first_week_lift = weekly_pivot["lift_percent"].iloc[0]
last_week_lift = weekly_pivot["lift_percent"].iloc[-1]

st.metric(
    "Change in Lift: First to Last Week",
    f"{last_week_lift - first_week_lift:+.2f} percentage points"
)

st.subheader("Weekly Experiment Order Totals")

total_check = (
    weekly_summary.groupby("experiment_group")["night_orders"]
    .sum()
    .reset_index()
)

st.dataframe(total_check, use_container_width=True, hide_index=True)


st.caption("Zippto Night Owl | Data Analyst (Gen AI) Project")

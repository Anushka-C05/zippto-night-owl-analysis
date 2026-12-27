import streamlit as st
import pandas as pd
import plotly.express as px
import numpy as np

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


# ============================================================
# OPTIONAL TASK 3: ZIPPTO ASK-DATA CHAT
# Dataset-grounded conversational analytics assistant
# ============================================================

st.divider()
st.header("🤖 Ask-Data Chat")
st.write(
    "Ask questions about Zippto's orders, profitability, "
    "cities, delivery performance and experiment results."
)

st.caption(
    "Answers use the project dataset and verified analysis results. "
    "Dashboard filters are applied to dataset-based answers."
)


def answer_zippto_question(question, data):

    q = question.lower().strip()

    if data.empty:
        return "No data is available under the currently selected dashboard filters."

    d = data.copy()

    # Standardize order identifier
    if "order_id" in d.columns:
        d["_order_key"] = d["order_id"].astype(str)
    else:
        d["_order_key"] = d.index.astype(str)

    # Identify night orders
    if "hour_band" in d.columns:
        night = d[
            d["hour_band"].astype(str).str.strip().str.lower() == "night"
        ].copy()
    else:
        night = d.iloc[0:0].copy()

    # --------------------------------------------------------
    # 1. EXPERIMENT QUESTIONS
    # These are verified full-project experiment results.
    # --------------------------------------------------------

    if any(word in q for word in [
        "experiment", "free delivery", "free-delivery",
        "control group", "promotion"
    ]):

        if any(word in q for word in ["profitable", "profit", "margin"]):
            return (
                "Free delivery increased night-order frequency by 14.85%, "
                "but reduced contribution margin per assigned user by ₹19.38. "
                "The margin impact was statistically significant. "
                "Therefore, free delivery increased engagement but was "
                "not financially attractive under the tested conditions."
            )

        return (
            "Experiment findings:\n\n"
            "• Control conversion rate: 21.18%\n"
            "• Free-delivery conversion rate: 21.53%\n"
            "• Conversion difference: +0.35 percentage points "
            "(not statistically significant)\n"
            "• Night orders per assigned user: 0.6501 (Control) "
            "vs 0.7467 (Free Delivery)\n"
            "• Frequency lift: +14.85% (significant)\n"
            "• AOV: ₹474.34 (Control) vs ₹473.89 (Free Delivery)\n"
            "• Margin per assigned user: -₹6.18 (Control) "
            "vs -₹25.56 (Free Delivery)\n\n"
            "Conclusion: Free delivery increased ordering frequency "
            "but significantly worsened contribution margin."
        )

    # --------------------------------------------------------
    # 2. FORECAST QUESTIONS
    # --------------------------------------------------------

    if any(word in q for word in ["forecast", "predict", "next four weeks"]):

        return (
            "Four-week historical forecast exercise:\n\n"
            "• Selected method: 4-Week Moving Average\n"
            "• Validation MAE: 89.12 orders\n"
            "• Forecast per week: approximately 3,570 night orders\n"
            "• Total forecast: 14,280 night orders\n"
            "• Forecast period: 23 November to 14 December 2026\n\n"
            "This forecast was based on eight complete historical weeks "
            "ending 16 November 2026. It is a historical forecast exercise, "
            "not a current future prediction."
        )

    # --------------------------------------------------------
    # 3. DAY OF WEEK / WEEKEND QUESTIONS
    # --------------------------------------------------------

    date_col = next(
        (c for c in [
            "created_at_ist", "order_date",
            "created_at", "order_timestamp", "date"
        ] if c in night.columns),
        None
    )

    day_words = [
        "weekday", "weekend", "day of week",
        "which day", "saturday", "sunday",
        "monday", "tuesday", "wednesday",
        "thursday", "friday"
    ]

    if any(word in q for word in day_words):

        if date_col is None:
            return "A date column is unavailable, so day-of-week analysis cannot be calculated."

        dates = pd.to_datetime(night[date_col], errors="coerce")
        valid = night.loc[dates.notna()].copy()
        valid["_date"] = dates[dates.notna()].dt.date

        if valid.empty:
            return "No valid night-order dates are available."

        daily = valid.groupby("_date").size().reset_index(name="orders")
        daily["_day"] = pd.to_datetime(daily["_date"])
        daily["_day_name"] = daily["_day"].dt.day_name()
        daily["_day_type"] = np.where(
            daily["_day"].dt.dayofweek >= 5,
            "Weekend",
            "Weekday"
        )

        if "weekend" in q or "weekday" in q:

            comparison = daily.groupby("_day_type")["orders"].mean()

            return (
                "Average night orders per observed calendar day:\n\n"
                + comparison.round(2).to_string()
                + "\n\nThis comparison uses observed dates in the currently "
                "selected dataset."
            )

        by_day = (
            valid.assign(
                _day_name=pd.to_datetime(valid["_date"]).dt.day_name()
            )
            .groupby("_day_name")
            .size()
            .sort_values(ascending=False)
        )

        return (
            "Night orders by day of week:\n\n"
            + by_day.to_string()
            + f"\n\nHighest observed day: {by_day.index[0]} "
            f"({int(by_day.iloc[0]):,} orders)."
        )

    # --------------------------------------------------------
    # 4. CITY QUESTIONS
    # --------------------------------------------------------

    if "city" in q or "which location" in q:

        if "city" not in night.columns:
            return "City information is unavailable."

        if "contribution_margin" in night.columns:

            city_stats = (
                night.groupby("city")
                .agg(
                    orders=("_order_key", "nunique"),
                    avg_margin=("contribution_margin", "mean"),
                    total_margin=("contribution_margin", "sum")
                )
                .sort_values("avg_margin")
            )

            if any(word in q for word in [
                "worst", "lowest", "loss", "least"
            ]):
                result = city_stats.iloc[0]
                return (
                    f"Worst night contribution margin per order: "
                    f"{city_stats.index[0]}.\n\n"
                    f"Average margin per order: ₹{result['avg_margin']:.2f}\n"
                    f"Total margin: ₹{result['total_margin']:,.2f}\n"
                    f"Orders: {int(result['orders']):,}"
                )

            if any(word in q for word in [
                "best", "highest", "profitable"
            ]):
                result = city_stats.iloc[-1]
                return (
                    f"Best night contribution margin per order: "
                    f"{city_stats.index[-1]}.\n\n"
                    f"Average margin per order: ₹{result['avg_margin']:.2f}\n"
                    f"Total margin: ₹{result['total_margin']:,.2f}"
                )

            return "Night city-wise contribution margins:\n\n" + city_stats.round(2).to_string()

        return "City contribution margin data is unavailable."

    # --------------------------------------------------------
    # 5. NIGHT VS DAY PROFITABILITY
    # --------------------------------------------------------

    if any(word in q for word in [
        "margin", "profitability", "profitable", "loss", "profit"
    ]):

        if not {"hour_band", "contribution_margin"}.issubset(d.columns):
            return "Contribution margin information is unavailable."

        summary = (
            d.groupby("hour_band")
            .agg(
                orders=("_order_key", "nunique"),
                total_margin=("contribution_margin", "sum"),
                avg_margin=("contribution_margin", "mean")
            )
        )

        return (
            "Contribution margin comparison:\n\n"
            + summary.round(2).to_string()
            + "\n\nA negative average margin means the operation "
            "loses money per order on average."
        )

    # --------------------------------------------------------
    # 6. DELIVERY PERFORMANCE
    # --------------------------------------------------------

    if any(word in q for word in [
        "on time", "on-time", "delivery performance", "late delivery"
    ]):

        if "on_time" not in d.columns:
            return "On-time delivery information is unavailable."

        result = (
            d.groupby("hour_band")["on_time"]
            .apply(
                lambda x: x.astype(str).str.lower()
                .isin(["true", "1", "yes"]).mean() * 100
            )
        )

        return (
            "On-time delivery rate by hour band:\n\n"
            + result.round(2).to_string()
            + "\n\nHigher percentages indicate better delivery performance."
        )

    # --------------------------------------------------------
    # 7. REPEAT CUSTOMER QUESTIONS
    # --------------------------------------------------------

    if "repeat" in q or "returning customer" in q:

        if "customer_id" not in night.columns:
            return "Customer information is unavailable."

        customer_orders = night.groupby("customer_id")["_order_key"].nunique()

        repeat_rate = (
            customer_orders.ge(2).mean() * 100
            if len(customer_orders) else 0
        )

        return (
            f"Night repeat customer rate: {repeat_rate:.2f}%.\n\n"
            "This represents the share of distinct night customers "
            "who placed at least two night orders in the selected data."
        )

    # --------------------------------------------------------
    # 8. AOV QUESTIONS
    # --------------------------------------------------------

    if any(word in q for word in [
        "aov", "average order value", "average spend"
    ]):

        if "gmv" not in d.columns:
            return "GMV information is unavailable."

        result = d.groupby("hour_band")["gmv"].mean()

        return (
            "Average order value by hour band:\n\n"
            + result.round(2).to_string()
        )

    # --------------------------------------------------------
    # 9. ORDER VOLUME QUESTIONS
    # --------------------------------------------------------

    if any(word in q for word in [
        "order", "demand", "volume", "how many"
    ]):

        if "hour_band" in d.columns:
            result = (
                d.groupby("hour_band")["_order_key"]
                .nunique()
            )

            return (
                "Orders by hour band:\n\n"
                + result.to_string()
                + f"\n\nTotal orders in selected data: "
                f"{d['_order_key'].nunique():,}"
            )

    # --------------------------------------------------------
    # 10. DEFAULT RESPONSE
    # --------------------------------------------------------

    return (
        "I couldn't identify that question yet.\n\n"
        "Try asking:\n"
        "• Which city has the worst night margin?\n"
        "• Are night orders profitable?\n"
        "• Is free delivery profitable?\n"
        "• What is the night repeat rate?\n"
        "• Compare weekday and weekend orders.\n"
        "• What is the four-week forecast?\n"
        "• What is the on-time delivery rate?"
    )


# ------------------------------------------------------------
# CHAT INTERFACE
# ------------------------------------------------------------

if "ask_data_messages" not in st.session_state:
    st.session_state.ask_data_messages = []

# Display previous messages
for message in st.session_state.ask_data_messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Ask a new question
user_question = st.chat_input(
    "Ask something about Zippto's data..."
)

if user_question:

    st.session_state.ask_data_messages.append({
        "role": "user",
        "content": user_question
    })

    with st.chat_message("user"):
        st.markdown(user_question)

    response = answer_zippto_question(user_question, df)

    st.session_state.ask_data_messages.append({
        "role": "assistant",
        "content": response
    })

    with st.chat_message("assistant"):
        st.markdown(response)

# Clear chat history
if st.button("Clear Chat History"):
    st.session_state.ask_data_messages = []
    st.rerun()

st.caption(
    "Ask-Data Chat | Answers are calculated from the selected dataset "
    "or use verified full-project experiment and forecast results."
)

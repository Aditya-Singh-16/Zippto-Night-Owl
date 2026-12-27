
import streamlit as st
import pandas as pd
import plotly.express as px
import json
from pathlib import Path

# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Zippto Night Owl | Analytics",
    page_icon="🌙",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent
PROJECT_DIR = BASE_DIR.parent
DATA_DIR = PROJECT_DIR / "data" / "processed"
RAW_DIR = PROJECT_DIR / "data" / "raw" / "zippto_night_owl_v1.1"

LAUNCH_DATE = pd.Timestamp("2026-09-28")
PURPLE = "#9B87F5"
PURPLE_LIGHT = "#C4B5FD"
PINK = "#D8B4FE"

# =========================================================
# DARK CINEMATIC THEME
# =========================================================

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #080D1B 0%, #11152B 55%, #17112D 100%);
    color: #F8FAFC;
}

header[data-testid="stHeader"] {
    background: rgba(8, 13, 27, 0.95);
}

section[data-testid="stSidebar"] {
    background: #0B1020;
    border-right: 1px solid #34304D;
}

section[data-testid="stSidebar"] > div {
    background: #0B1020;
}

h1, h2, h3 {
    color: #E9D5FF !important;
}

p, label, span, div {
    color: inherit;
}

.metric-card {
    background: linear-gradient(135deg, #171C35, #252044);
    border: 1px solid #51447A;
    border-radius: 14px;
    padding: 19px;
    min-height: 120px;
    box-shadow: 0 5px 20px rgba(0,0,0,0.20);
}

.metric-label {
    color: #C4B5FD;
    font-size: 14px;
    margin-bottom: 9px;
}

.metric-value {
    color: #FFFFFF;
    font-size: 27px;
    font-weight: 700;
}

.metric-note {
    color: #A5A3B8;
    font-size: 12px;
    margin-top: 7px;
}

.section-heading {
    color: #C4B5FD;
    font-size: 23px;
    font-weight: 700;
    margin-top: 20px;
    margin-bottom: 15px;
}

.stButton > button {
    background: #17152D;
    color: #E9D5FF;
    border: 1px solid #51447A;
    border-radius: 9px;
    min-height: 43px;
    font-weight: 600;
    transition: 0.2s;
}

.stButton > button:hover {
    background: #35275E;
    color: white;
    border: 1px solid #A78BFA;
}

div[data-testid="stDataFrame"] {
    border: 1px solid #51447A;
    border-radius: 9px;
    overflow: hidden;
}

hr {
    border-color: #34304D;
}

footer {
    visibility: hidden;
}

/* FORCE DARK PURPLE TABLE BACKGROUND */

[data-testid="stTable"] {
    background-color: #17152D !important;
    border: 1px solid #A78BFA !important;
    border-radius: 10px !important;
    overflow: hidden !important;
}

[data-testid="stTable"] table {
    background-color: #17152D !important;
    color: #E9D5FF !important;
    border-collapse: collapse !important;
    width: 100% !important;
}

[data-testid="stTable"] thead tr th {
    background-color: #6C3FC5 !important;
    color: #FFFFFF !important;
    border: 1px solid #A78BFA !important;
}

[data-testid="stTable"] tbody tr td {
    background-color: #17152D !important;
    color: #E9D5FF !important;
    border: 1px solid #51447A !important;
}

[data-testid="stTable"] tbody tr:nth-child(even) td {
    background-color: #211B3B !important;
}
/* Dashboard footer */
.dashboard-footer {
    margin-top: 60px;
    padding: 20px;
    text-align: center;
    background: linear-gradient(90deg, #17152D, #241744);
    border-top: 2px solid #6C3FC5;
    border-radius: 10px 10px 0 0;
    color: #C4B5FD;
    font-size: 13px;
}

.dashboard-footer p {
    margin: 5px 0;
}

</style>
""", unsafe_allow_html=True)


# =========================================================
# DATA LOADING
# =========================================================

@st.cache_data
def load_data():

    orders = pd.read_csv(DATA_DIR / "clean_orders.csv")

    orders["created_at_ist"] = pd.to_datetime(
        orders["created_at_ist"],
        errors="coerce"
    )

    stores = pd.read_csv(RAW_DIR / "stores.csv")

    rider_cost = pd.read_csv(
        RAW_DIR / "cost_rider_by_hour.csv"
    )

    experiment = pd.read_csv(
        RAW_DIR / "experiment_assignment.csv"
    )

    with open(RAW_DIR / "cost_sheet.json", "r") as file:
        cost_sheet = json.load(file)

    answers = pd.read_csv(
        DATA_DIR / "zippto_night_owl_final_answers.csv"
    )

    audit = pd.read_csv(
        DATA_DIR / "data_quality_audit.csv"
    )

    return (
        orders,
        stores,
        rider_cost,
        experiment,
        cost_sheet,
        answers,
        audit
    )


try:
    (
        orders,
        stores,
        rider_cost,
        experiment,
        cost_sheet,
        answers,
        audit
    ) = load_data()

except Exception as error:
    st.error(f"Unable to load dashboard data: {error}")
    st.info(
        "Check that the assignment files and processed CSV files "
        "are present in their expected folders."
    )
    st.stop()


# =========================================================
# PREPARE ORDER DATA
# =========================================================

orders["order_hour"] = orders["created_at_ist"].dt.hour
orders["order_date"] = orders["created_at_ist"].dt.date

orders["period"] = "Day"
orders.loc[
    orders["order_hour"].between(0, 3),
    "period"
] = "Night"

since_launch = orders[
    orders["created_at_ist"] >= LAUNCH_DATE
].copy()

delivered_all = orders[
    orders["status"] == "DELIVERED"
].copy()

delivered = since_launch[
    since_launch["status"] == "DELIVERED"
].copy()

delivered["on_time"] = (
    delivered["delivered_minutes"]
    <= delivered["promised_minutes"]
)

# Rider cost lookup
rider_lookup = rider_cost.set_index(
    "hour"
)["rider_cost_per_order"]

delivered["rider_cost"] = (
    delivered["order_hour"].map(rider_lookup)
)

# Revenue and packaging cost
gross_margin = cost_sheet["gross_margin_on_goods"]
packaging_cost = cost_sheet["packaging_cost_per_order"]
night_store_cost = cost_sheet[
    "night_store_cost_per_store_per_night_inr"
]

delivered["net_revenue"] = (
    (delivered["gmv"] - delivered["discount"]) * gross_margin
    + delivered["delivery_fee"]
)

delivered["packaging_cost"] = packaging_cost

delivered["contribution_before_refunds"] = (
    delivered["net_revenue"]
    - delivered["packaging_cost"]
    - delivered["rider_cost"]
)

# =========================================================
# LINK REFUNDS TO ORIGINAL DELIVERED ORDERS
# =========================================================

refunds = orders[
    orders["status"] == "REFUNDED"
].copy()

refunds["original_order_id"] = (
    refunds["order_id"].str.replace(r"-R$", "", regex=True)
)

original_lookup = delivered[
    [
        "order_id",
        "customer_id",
        "city_clean",
        "period",
        "created_at_ist"
    ]
].rename(columns={
    "city_clean": "original_city",
    "period": "original_period",
    "created_at_ist": "original_created_at"
})

refunds = refunds.merge(
    original_lookup,
    left_on="original_order_id",
    right_on="order_id",
    how="inner"
)

refunds["refund_revenue"] = (
    (refunds["gmv"] - refunds["discount"]) * gross_margin
    + refunds["delivery_fee"]
)

refund_adjustment = (
    refunds.groupby("original_order_id")
    .agg(
        refund_revenue=("refund_revenue", "sum"),
        refund_gmv=("gmv", "sum")
    )
    .reset_index()
)

delivered = delivered.merge(
    refund_adjustment,
    left_on="order_id",
    right_on="original_order_id",
    how="left"
)

delivered["refund_revenue"] = (
    delivered["refund_revenue"].fillna(0)
)

delivered["refund_gmv"] = (
    delivered["refund_gmv"].fillna(0)
)

delivered["revenue_after_refunds"] = (
    delivered["net_revenue"]
    + delivered["refund_revenue"]
)

delivered["contribution_before_store_cost"] = (
    delivered["revenue_after_refunds"]
    - delivered["packaging_cost"]
    - delivered["rider_cost"]
)

# =========================================================
# NIGHT STORE COST
# =========================================================

night_stores = stores[
    stores["night_enabled"] == True
].copy()

last_date = since_launch["created_at_ist"].max().normalize()

calendar_nights = len(
    pd.date_range(
        LAUNCH_DATE,
        last_date,
        freq="D"
    )
)

store_cost_by_city = (
    night_stores.groupby("city")
    .size()
    .reset_index(name="night_enabled_stores")
)

store_cost_by_city["night_store_cost"] = (
    store_cost_by_city["night_enabled_stores"]
    * calendar_nights
    * night_store_cost
)

total_night_store_cost = (
    store_cost_by_city["night_store_cost"].sum()
)

# =========================================================
# PERIOD SUMMARY
# =========================================================

period_summary = (
    delivered.groupby("period")
    .agg(
        delivered_orders=("order_id", "count"),
        total_gmv=("gmv", "sum"),
        total_contribution=(
            "contribution_before_store_cost",
            "sum"
        ),
        on_time_orders=("on_time", "sum")
    )
    .reset_index()
)

period_summary["night_store_cost"] = 0.0

period_summary.loc[
    period_summary["period"] == "Night",
    "night_store_cost"
] = total_night_store_cost

period_summary["final_contribution"] = (
    period_summary["total_contribution"]
    - period_summary["night_store_cost"]
)

period_summary["contribution_per_order"] = (
    period_summary["final_contribution"]
    / period_summary["delivered_orders"]
)

period_summary["average_order_value"] = (
    period_summary["total_gmv"]
    / period_summary["delivered_orders"]
)

period_summary["on_time_percent"] = (
    period_summary["on_time_orders"]
    / period_summary["delivered_orders"] * 100
)

# =========================================================
# CITY PERFORMANCE
# =========================================================

city_gmv = (
    delivered.groupby("city_clean")["gmv"]
    .sum()
    .reset_index(name="delivered_gmv")
)

refund_city = (
    refunds.groupby("original_city")["gmv"]
    .sum()
    .reset_index(name="refund_gmv")
)

city_gmv = city_gmv.merge(
    refund_city,
    left_on="city_clean",
    right_on="original_city",
    how="left"
)

city_gmv["refund_gmv"] = city_gmv["refund_gmv"].fillna(0)

city_gmv["net_gmv"] = (
    city_gmv["delivered_gmv"] + city_gmv["refund_gmv"]
)

city_gmv = city_gmv.sort_values(
    "net_gmv",
    ascending=False
)

night_city = delivered[
    delivered["period"] == "Night"
].copy()

night_city_summary = (
    night_city.groupby("city_clean")
    .agg(
        delivered_night_orders=("order_id", "count"),
        contribution_before_store_cost=(
            "contribution_before_store_cost",
            "sum"
        )
    )
    .reset_index()
)

night_city_summary = night_city_summary.merge(
    store_cost_by_city,
    left_on="city_clean",
    right_on="city",
    how="left"
)

night_city_summary["night_store_cost"] = (
    night_city_summary["night_store_cost"].fillna(0)
)

night_city_summary["final_contribution"] = (
    night_city_summary["contribution_before_store_cost"]
    - night_city_summary["night_store_cost"]
)

night_city_summary["contribution_per_order"] = (
    night_city_summary["final_contribution"]
    / night_city_summary["delivered_night_orders"]
)

# =========================================================
# CUSTOMER ANALYSIS
# =========================================================

night_customer_counts = (
    night_city.groupby("customer_id")["order_id"]
    .count()
)

customers_with_night_order = len(night_customer_counts)

repeat_customers = (
    night_customer_counts >= 2
).sum()

repeat_rate = (
    repeat_customers / customers_with_night_order * 100
    if customers_with_night_order else 0
)

# =========================================================
# REFUND ANALYSIS
# =========================================================

refund_summary = (
    delivered.groupby("period")
    .agg(
        original_gmv=("gmv", "sum"),
        refunded_gmv=("refund_gmv", "sum")
    )
    .reset_index()
)

refund_summary["refunded_gmv"] = (
    refund_summary["refunded_gmv"].abs()
)

refund_summary["refund_rate"] = (
    refund_summary["refunded_gmv"]
    / refund_summary["original_gmv"] * 100
)

# =========================================================
# EXPERIMENT ANALYSIS
# =========================================================

night_orders_per_customer = (
    night_city.groupby("customer_id")["order_id"]
    .count()
    .reset_index(name="night_orders")
)

experiment_results = experiment.merge(
    night_orders_per_customer,
    on="customer_id",
    how="left"
)

experiment_results["night_orders"] = (
    experiment_results["night_orders"].fillna(0)
)

experiment_summary = (
    experiment_results.groupby("experiment_group")
    .agg(
        assigned_users=("customer_id", "count"),
        total_night_orders=("night_orders", "sum"),
        average_orders_per_user=("night_orders", "mean")
    )
    .reset_index()
)

control_average = experiment_summary.loc[
    experiment_summary["experiment_group"] == "control",
    "average_orders_per_user"
].iloc[0]

free_average = experiment_summary.loc[
    experiment_summary["experiment_group"] == "free_delivery",
    "average_orders_per_user"
].iloc[0]

experiment_lift = (
    (free_average - control_average) / control_average * 100
    if control_average else 0
)

# =========================================================
# DATA QUALITY
# =========================================================

raw_orders = pd.read_csv(
    RAW_DIR / "orders.csv",
    usecols=["created_at"]
)

utc_rows = (
    raw_orders["created_at"]
    .astype(str)
    .str.endswith("Z")
    .sum()
)

duplicate_rows = 3702

# =========================================================
# COMMON DISPLAY FUNCTIONS
# =========================================================

def metric_card(label, value, note=""):
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
            <div class="metric-note">{note}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def section_title(title):
    st.markdown(
        f'<div class="section-heading">{title}</div>',
        unsafe_allow_html=True
    )


def format_inr(value):
    return f"₹{value:,.2f}"


def purple_table(df, formats=None):
    styles = [
        {
            "selector": "th",
            "props": [
                ("background-color", "#6C3FC5"),
                ("color", "#FFFFFF"),
                ("border", "1px solid #A78BFA"),
                ("padding", "12px"),
                ("font-weight", "bold"),
                ("text-align", "left")
            ]
        },
        {
            "selector": "td",
            "props": [
                ("background-color", "#17152D"),
                ("color", "#E9D5FF"),
                ("border", "1px solid #51447A"),
                ("padding", "12px")
            ]
        },
        {
            "selector": "table",
            "props": [
                ("background-color", "#17152D"),
                ("border-collapse", "collapse"),
                ("width", "100%")
            ]
        }
    ]

    styled = df.style.set_table_styles(styles)

    if formats:
        styled = styled.format(formats)

    styled = styled.hide(axis="index")

    st.markdown(styled.to_html(), unsafe_allow_html=True)




def purple_chart(fig):

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#0B1020",
        plot_bgcolor="#11152B",

        font=dict(
            color="#E9D5FF",
            size=14
        ),

        title_font_color="#E9D5FF",
        legend_title_font_color="#C4B5FD",

        margin=dict(
            l=70,
            r=40,
            t=65,
            b=65
        )
    )

    # X-axis: purple labels and visible axis line
    fig.update_xaxes(
        showline=True,
        linecolor="#A78BFA",
        linewidth=2,
        showgrid=False,
        tickfont=dict(
            color="#C4B5FD",
            size=14
        ),
        title_font=dict(
            color="#C4B5FD",
            size=15
        ),
        tickcolor="#A78BFA",
        ticks="outside",
        automargin=True
    )

    # Y-axis: purple numbers and visible gridlines
    fig.update_yaxes(
        showline=True,
        linecolor="#A78BFA",
        linewidth=2,
        showgrid=True,
        gridcolor="#51447A",
        gridwidth=1,
        tickfont=dict(
            color="#C4B5FD",
            size=14
        ),
        title_font=dict(
            color="#C4B5FD",
            size=15
        ),
        tickcolor="#A78BFA",
        ticks="outside",
        automargin=True
    )

    # Pie chart labels
    for trace in fig.data:
        if trace.type == "pie":
            trace.update(
                textfont=dict(
                    color="#FFFFFF",
                    size=14
                )
            )

    return fig




# =========================================================
# SIDEBAR NAVIGATION
# =========================================================

pages = [
    "Overview",
    "Night vs Day Analysis",
    "City Performance",
    "Contribution Profitability",
    "Customer & Refund Analysis",
    "Experiment Analysis",
    "Business Recommendations"
]

if "page" not in st.session_state:
    st.session_state.page = "Overview"

with st.sidebar:

    st.markdown(
        """
        <h2 style="color:#C4B5FD;">🌙 Zippto Night Owl</h2>
        <p style="color:#A5A3B8;">Analytics Navigation</p>
        <hr>
        """,
        unsafe_allow_html=True
    )

    for page in pages:

        if st.button(
            page,
            key=f"nav_{page}",
            use_container_width=True
        ):
            st.session_state.page = page

    st.markdown("---")
    st.caption("16-week delivery analytics")
    st.caption("Night window: 00:00–04:00 IST")


# =========================================================
# HEADER
# =========================================================

st.markdown(
    """
    <h1 style="color:#FFFFFF; margin-bottom:0;">
        🌙 Zippto Night Owl
    </h1>
    <p style="color:#C4B5FD; font-size:16px;">
        Late-Night Food Delivery Analytics |
        Data-Driven Business Insights
    </p>
    """,
    unsafe_allow_html=True
)

st.markdown("---")


# =========================================================
# PAGE 1: OVERVIEW
# =========================================================

if st.session_state.page == "Overview":

    st.subheader("Business Performance Overview")

    total_delivered = len(delivered_all)
    launch_delivered = len(delivered)
    night_orders = len(night_city)

    night_share = (
        night_orders / launch_delivered * 100
        if launch_delivered else 0
    )

    night_contribution = period_summary.loc[
        period_summary["period"] == "Night",
        "contribution_per_order"
    ].iloc[0]

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        metric_card(
            "Total Delivered Orders",
            f"{total_delivered:,}",
            "All 16 weeks"
        )

    with col2:
        metric_card(
            "Orders Since Launch",
            f"{launch_delivered:,}",
            "From 28 September 2026"
        )

    with col3:
        metric_card(
            "Night Order Share",
            f"{night_share:.2f}%",
            "00:00–04:00 IST"
        )

    with col4:
        metric_card(
            "Night Contribution / Order",
            format_inr(night_contribution),
            "After night-store costs"
        )

    section_title("Night vs Day Business Performance")

    col1, col2 = st.columns(2)

    with col1:
        fig = px.pie(
            period_summary,
            names="period",
            values="delivered_orders",
            hole=0.55,
            color="period",
            color_discrete_map={
                "Day": "#51447A",
                "Night": "#A78BFA"
            },
            title="Delivered Orders: Day vs Night"
        )

        st.plotly_chart(
            purple_chart(fig),
            use_container_width=True
        )

    with col2:
        fig = px.bar(
            period_summary,
            x="period",
            y="contribution_per_order",
            color="period",
            text="contribution_per_order",
            color_discrete_map={
                "Day": "#51447A",
                "Night": "#A78BFA"
            },
            title="Contribution Per Order"
        )

        fig.update_traces(
            texttemplate="₹%{text:.2f}",
            textposition="outside"
        )

        st.plotly_chart(
            purple_chart(fig),
            use_container_width=True
        )

    section_title("Top Cities by Net GMV")

    fig = px.bar(
        city_gmv,
        x="city_clean",
        y="net_gmv",
        text="net_gmv",
        color="net_gmv",
        color_continuous_scale=["#51447A", "#A78BFA", "#E9D5FF"],
        title="Net GMV Since Launch"
    )

    fig.update_traces(
        texttemplate="₹%{text:,.0f}",
        textposition="outside"
    )

    st.plotly_chart(
        purple_chart(fig),
        use_container_width=True
    )


# =========================================================
# PAGE 2: NIGHT VS DAY
# =========================================================

elif st.session_state.page == "Night vs Day Analysis":

    st.subheader("Night vs Day Analysis")

    col1, col2 = st.columns(2)

    with col1:
        metric_card(
            "Day Average Order Value",
            format_inr(
                period_summary.loc[
                    period_summary["period"] == "Day",
                    "average_order_value"
                ].iloc[0]
            )
        )

    with col2:
        metric_card(
            "Night Average Order Value",
            format_inr(
                period_summary.loc[
                    period_summary["period"] == "Night",
                    "average_order_value"
                ].iloc[0]
            )
        )

    section_title("Performance Comparison")

    comparison = period_summary[
        [
            "period",
            "delivered_orders",
            "average_order_value",
            "on_time_percent",
            "contribution_per_order"
        ]
    ].copy()

    comparison.columns = [
        "Period",
        "Delivered Orders",
        "Average Order Value",
        "On-Time Delivery %",
        "Contribution Per Order"
    ]

    purple_table(
    comparison,
    formats={
        "Average Order Value": "₹{:,.2f}",
        "On-Time Delivery %": "{:.2f}%",
        "Contribution Per Order": "₹{:,.2f}"
    }
)

    col1, col2 = st.columns(2)

    with col1:
        fig = px.bar(
            period_summary,
            x="period",
            y="on_time_percent",
            text="on_time_percent",
            color="period",
            color_discrete_sequence=["#51447A", "#A78BFA"],
            title="On-Time Delivery Percentage"
        )

        fig.update_traces(
            texttemplate="%{text:.2f}%",
            textposition="outside"
        )

        st.plotly_chart(
            purple_chart(fig),
            use_container_width=True
        )

    with col2:
        fig = px.bar(
            period_summary,
            x="period",
            y="average_order_value",
            text="average_order_value",
            color="period",
            color_discrete_sequence=["#51447A", "#A78BFA"],
            title="Average Order Value"
        )

        fig.update_traces(
            texttemplate="₹%{text:.2f}",
            textposition="outside"
        )

        st.plotly_chart(
            purple_chart(fig),
            use_container_width=True
        )


# =========================================================
# PAGE 3: CITY PERFORMANCE
# =========================================================

elif st.session_state.page == "City Performance":

    st.subheader("City Performance")

    section_title("Net GMV Ranking")

    fig = px.bar(
        city_gmv,
        x="city_clean",
        y="net_gmv",
        text="net_gmv",
        color="net_gmv",
        color_continuous_scale=["#51447A", "#A78BFA"],
        title="City-wise Net GMV"
    )

    fig.update_traces(
        texttemplate="₹%{text:,.0f}",
        textposition="outside"
    )

    st.plotly_chart(
        purple_chart(fig),
        use_container_width=True
    )

    section_title("Night Contribution by City")

    city_display = night_city_summary[
        [
            "city_clean",
            "delivered_night_orders",
            "night_store_cost",
            "final_contribution",
            "contribution_per_order"
        ]
    ].copy()

    city_display.columns = [
        "City",
        "Night Orders",
        "Night Store Cost",
        "Final Contribution",
        "Contribution Per Night Order"
    ]

    purple_table(
    city_display,
    formats={
        "Delivered Night Orders": "{:,.0f}",
        "Contribution Before Store Cost": "₹{:,.2f}",
        "Night Store Cost": "₹{:,.2f}",
        "Final Contribution": "₹{:,.2f}",
        "Contribution Per Night Order": "₹{:,.2f}"
    }
)

    fig = px.bar(
        night_city_summary.sort_values(
            "contribution_per_order"
        ),
        x="city_clean",
        y="contribution_per_order",
        text="contribution_per_order",
        color="contribution_per_order",
        color_continuous_scale=["#A78BFA", "#51447A"],
        title="Night Contribution Per Order by City"
    )

    fig.update_traces(
        texttemplate="₹%{text:.2f}",
        textposition="outside"
    )

    st.plotly_chart(
        purple_chart(fig),
        use_container_width=True
    )


# =========================================================
# PAGE 4: CONTRIBUTION PROFITABILITY
# =========================================================

elif st.session_state.page == "Contribution Profitability":

    st.subheader("Contribution Profitability")

    col1, col2, col3 = st.columns(3)

    with col1:
        metric_card(
            "Night Store Cost",
            format_inr(total_night_store_cost),
            f"{calendar_nights} calendar nights"
        )

    with col2:
        metric_card(
            "Night Store Cost per Store-Night",
            format_inr(night_store_cost),
            "Fixed operating cost"
        )

    with col3:
        metric_card(
            "Night-Enabled Stores",
            str(len(night_stores)),
            "Across four cities"
        )

    section_title("Contribution Breakdown")

    profitability = period_summary[
        [
            "period",
            "total_contribution",
            "night_store_cost",
            "final_contribution",
            "contribution_per_order"
        ]
    ].copy()

    profitability.columns = [
        "Period",
        "Contribution Before Store Cost",
        "Night Store Cost",
        "Final Contribution",
        "Contribution Per Order"
    ]

    purple_table(
    profitability,
    formats={
        "Delivered Orders": "{:,.0f}",
        "Contribution Before Store Cost": "₹{:,.2f}",
        "Night Store Cost": "₹{:,.2f}",
        "Final Contribution": "₹{:,.2f}",
        "Contribution Per Order": "₹{:,.2f}"
    }
)
    fig = px.bar(
        period_summary,
        x="period",
        y=["total_contribution", "night_store_cost"],
        barmode="group",
        title="Contribution Before Store Cost vs Fixed Store Cost",
        color_discrete_sequence=["#A78BFA", "#51447A"]
    )

    st.plotly_chart(
        purple_chart(fig),
        use_container_width=True
    )

    section_title("Cost Assumptions")

    st.write(
        f"**Gross margin on goods:** {gross_margin * 100:.0f}%"
    )

    st.write(
        f"**Packaging cost per delivered order:** "
        f"{format_inr(packaging_cost)}"
    )

    st.write(
        f"**Night store cost per store-night:** "
        f"{format_inr(night_store_cost)}"
    )

    st.write(
        "**Rider costs:** Hour-based rates from the assignment cost file."
    )

    st.info(
        "Night store cost includes all enabled store-nights, "
        "including nights with zero orders."
    )


# =========================================================
# PAGE 5: CUSTOMER & REFUND ANALYSIS
# =========================================================

elif st.session_state.page == "Customer & Refund Analysis":

    st.subheader("Customer & Refund Analysis")

    col1, col2 = st.columns(2)

    with col1:
        metric_card(
            "Customers with Night Orders",
            f"{customers_with_night_order:,}"
        )

    with col2:
        metric_card(
            "Night Repeat Rate",
            f"{repeat_rate:.2f}%",
            f"{repeat_customers:,} repeat customers"
        )

    section_title("Refund Rate: Day vs Night")

    refund_display = refund_summary[
        ["period", "original_gmv", "refunded_gmv", "refund_rate"]
    ].copy()

    refund_display.columns = [
        "Period",
        "Original GMV",
        "Refunded GMV",
        "Refund Rate"
    ]

    purple_table(
    refund_display,
    formats={
        "Orders": "{:,.0f}",
        "GMV": "₹{:,.2f}",
        "Refunded GMV": "₹{:,.2f}",
        "Refund Rate": "{:.2f}%"
    }
)

    fig = px.bar(
        refund_summary,
        x="period",
        y="refund_rate",
        text="refund_rate",
        color="period",
        color_discrete_sequence=["#51447A", "#A78BFA"],
        title="Refund Rate by Period"
    )

    fig.update_traces(
        texttemplate="%{text:.2f}%",
        textposition="outside"
    )

    st.plotly_chart(
        purple_chart(fig),
        use_container_width=True
    )


# =========================================================
# PAGE 6: EXPERIMENT ANALYSIS
# =========================================================

elif st.session_state.page == "Experiment Analysis":

    st.subheader("Free Delivery Experiment")

    col1, col2, col3 = st.columns(3)

    with col1:
        metric_card(
            "Control Average",
            f"{control_average:.4f}",
            "Night orders per assigned user"
        )

    with col2:
        metric_card(
            "Free Delivery Average",
            f"{free_average:.4f}",
            "Night orders per assigned user"
        )

    with col3:
        metric_card(
            "Percentage Lift",
            f"+{experiment_lift:.2f}%",
            "Compared with control"
        )

    section_title("Experiment Group Comparison")

    experiment_display = experiment_summary.copy()

    experiment_display.columns = [
        "Experiment Group",
        "Assigned Users",
        "Night Orders",
        "Average Night Orders per User"
    ]

    purple_table(
    experiment_display,
    formats={
        "Assigned Users": "{:,.0f}",
        "Delivered Night Orders": "{:,.0f}",
        "Average Night Orders Per User": "{:.4f}",
        "Lift": "{:.2f}%"
    }
)

    fig = px.bar(
        experiment_summary,
        x="experiment_group",
        y="average_orders_per_user",
        text="average_orders_per_user",
        color="experiment_group",
        color_discrete_sequence=["#51447A", "#A78BFA"],
        title="Average Night Orders per Assigned User"
    )

    fig.update_traces(
        texttemplate="%{text:.4f}",
        textposition="outside"
    )

    st.plotly_chart(
        purple_chart(fig),
        use_container_width=True
    )

    st.warning(
        "The percentage lift is a descriptive comparison. "
        "It does not by itself establish statistical significance "
        "or prove causality."
    )


# =========================================================
# PAGE 7: BUSINESS RECOMMENDATIONS
# =========================================================

elif st.session_state.page == "Business Recommendations":

    st.subheader("Business Insights & Recommendations")

    st.markdown("### 1. Night Delivery Profitability")

    st.write(
        "Night orders represent a meaningful share of orders since launch, "
        "but the average night contribution is negative after fixed "
        "night-store costs."
    )

    st.markdown("### 2. City-Level Performance")

    worst_city = night_city_summary.sort_values(
        "contribution_per_order"
    ).iloc[0]

    st.write(
        f"{worst_city['city_clean']} has the lowest night contribution "
        f"per order at "
        f"{format_inr(worst_city['contribution_per_order'])}."
    )

    st.markdown("### 3. Customer Retention")

    st.write(
        f"The night repeat rate is {repeat_rate:.2f}%. "
        "This indicates strong repeat ordering among customers "
        "who have placed at least one night order."
    )

    st.markdown("### 4. Free Delivery Experiment")

    st.write(
        f"The free-delivery group recorded a "
        f"{experiment_lift:.2f}% higher average number of night "
        "orders per assigned user than the control group."
    )

    st.markdown("### 5. Recommended Actions")

    recommendations = [
        "Review night operating costs in cities with negative contribution.",
        "Improve order density per night-enabled store before expanding capacity.",
        "Investigate whether night delivery fees can better cover operating costs.",
        "Retain repeat night customers through targeted loyalty initiatives.",
        "Evaluate the free-delivery experiment with statistical testing before scaling.",
        "Monitor night refund rates and delivery performance regularly."
    ]

    for item in recommendations:
        st.markdown(f"- {item}")

    st.info(
        "The priority should be improving night contribution per order "
        "while preserving customer retention."
    )


# =========================================================
# FOOTER
# =========================================================

st.markdown("---")

st.markdown("""
<div class="dashboard-footer">
    <p><strong>🌙 ZIPPTO NIGHT OWL</strong></p>
    <p>Late-Night Food Delivery Analytics Dashboard</p>
    <p>© 2026 Zippto Night Owl | All Rights Reserved</p>
</div>
""", unsafe_allow_html=True)

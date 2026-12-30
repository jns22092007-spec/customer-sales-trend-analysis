"""Interactive Streamlit dashboard for customer sales trend analysis."""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from analysis import (
    build_analysis_export,
    calculate_kpis,
    clean_sales_data,
    customer_summary,
    forecast_next_month,
    grouped_sales,
    monthly_sales,
    rfm_segments,
)
from modules.data_cleaning import DataValidationError
from modules.visualizations import (
    bar_chart,
    monthly_trend_chart,
    revenue_histogram,
)

ROOT = Path(__file__).resolve().parent
DEMO_CSV = ROOT / "data" / "customer_sales.csv"
FILTER_KEYS = (
    "date_filter",
    "product_filter",
    "region_filter",
    "channel_filter",
    "customer_search",
)

st.set_page_config(
    page_title="Customer Sales Trend Analysis",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)
st.markdown(
    """
    <style>
    :root {
        --red: #102a43;
        --light-blue: #eaf2fb;
        --canvas: #f3f7fc;
        --muted: #52677e;
    }
    .stApp {background: var(--canvas); color: var(--navy);}
    .block-container {padding: 1.7rem 2.3rem 2.5rem; max-width: 1600px;}
    h1, h2, h3, h4 {color: var(--navy); letter-spacing: -0.02em;}
    [data-testid="stCaptionContainer"] {color: var(--muted);}
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #102a43 0%, #173d5c 100%);
        border-right: 1px solid #244968;
    }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] [data-testid="stCaptionContainer"],
    [data-testid="stSidebar"] [data-testid="stWidgetLabel"] {
        color: #f0f6fc !important;
    }
    [data-testid="stSidebar"] [data-testid="stCaptionContainer"] {color: #c6d6e5 !important;}
    [data-testid="stSidebar"] [data-testid="stAlert"] {
        background: #eaf2fb; color: var(--navy);
    }
    [data-testid="stSidebar"] [data-testid="stAlert"] * {color: var(--navy) !important;}
    [data-testid="stSidebar"] [data-baseweb="select"] > div,
    [data-testid="stSidebar"] [data-baseweb="input"] > div,
    [data-testid="stSidebar"] [data-testid="stDateInput"] > div,
    [data-testid="stSidebar"] [data-testid="stFileUploader"] section {
        background: #ffffff; color: var(--navy);
        border-color: #c8d7e6;
    }
    [data-testid="stSidebar"] [data-baseweb="select"] *,
    [data-testid="stSidebar"] input,
    [data-testid="stSidebar"] [data-testid="stFileUploader"] section * {
        color: var(--navy);
    }
    [data-testid="stSidebar"] button {
        color: var(--navy); border-color: #b9d3ed; background: #eaf2fb;
    }
    [data-testid="stSidebar"] button:hover {background: #d8e8f8; border-color: #ffffff;}
    [data-testid="stMetric"] {
        background: #ffffff; border: 1px solid #dce7f2;
        border-top: 3px solid #75a9e6; padding: 17px 18px;
        border-radius: 13px; min-height: 112px;
        box-shadow: 0 5px 16px rgba(16, 42, 67, 0.055);
    }
    [data-testid="stMetricLabel"] {
        color: #52677e !important; font-size: 0.83rem; font-weight: 650;
    }
    [data-testid="stMetricValue"] {
        color: #102a43 !important; font-size: 1.8rem !important;
        font-weight: 750 !important; line-height: 1.18;
    }
    [data-testid="stMetricDelta"] {font-weight: 650;}
    .dashboard-hero {
        background: linear-gradient(115deg, #102a43 0%, #1e4f78 72%, #2563a6 100%);
        padding: 1.7rem 2rem; border-radius: 18px; margin-bottom: 0.8rem;
        box-shadow: 0 12px 28px rgba(16, 42, 67, 0.14);
    }
    .dashboard-hero .eyebrow {
        color: #b9d9f7; text-transform: uppercase; letter-spacing: 0.13em;
        font-size: 0.76rem; font-weight: 700; margin: 0 0 0.4rem;
    }
    .dashboard-hero h1 {
        color: #ffffff !important; font-size: clamp(1.65rem, 3vw, 2.45rem);
        line-height: 1.15; margin: 0 0 0.55rem;
    }
    .dashboard-hero .hero-copy {
        color: #e4eef8; margin: 0; max-width: 780px; line-height: 1.55;
    }
    [data-testid="stTabs"] [role="tab"] {color: #52677e;}
    [data-testid="stTabs"] [role="tab"][aria-selected="true"] {
        color: #102a43; border-color: #2563eb;
    }
    [data-testid="stExpander"] {
        background: #ffffff; border: 1px solid #dce7f2; border-radius: 12px;
    }
    [data-testid="stDataFrame"] {border: 1px solid #dce7f2; border-radius: 10px;}
    @media (max-width: 900px) {
        .block-container {padding: 1.2rem 1.2rem 2rem;}
        [data-testid="stMetricValue"] {font-size: 1.55rem !important;}
    }
    @media (max-width: 640px) {
        .block-container {padding: 0.8rem 0.8rem 1.5rem;}
        .dashboard-hero {padding: 1.25rem 1.15rem; border-radius: 13px;}
        [data-testid="stMetric"] {padding: 13px; min-height: 96px;}
        [data-testid="stMetricValue"] {font-size: 1.35rem !important;}
        [data-testid="stHorizontalBlock"] {flex-wrap: wrap; gap: 0.65rem;}
        [data-testid="stHorizontalBlock"] > [data-testid="column"] {
            flex: 1 1 calc(50% - 0.65rem) !important;
            min-width: min(100%, 150px);
        }
    }
    @media (max-width: 420px) {
        [data-testid="stHorizontalBlock"] > [data-testid="column"] {
            flex-basis: 100% !important;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data(show_spinner=False)
def load_demo_csv() -> pd.DataFrame:
    """Load the bundled, explicitly synthetic demonstration dataset."""
    return pd.read_csv(DEMO_CSV)


st.sidebar.title("📊 Sales Analytics")
st.sidebar.caption("Explore sales, customers, products, and regions.")
st.markdown("""
<style>

/* CSV upload section */
section[data-testid="stSidebar"] [data-testid="stFileUploader"] {
    background-color: #EAF3FF !important;
    padding: 12px !important;
    border-radius: 12px !important;
    border: 2px solid #60A5FA !important;
}

/* Upload heading */
section[data-testid="stSidebar"] [data-testid="stFileUploader"] label p {
    color: #123B70 !important;
    font-size: 17px !important;
    font-weight: 800 !important;
}

/* Upload area */
section[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] {
    background-color: #FFFFFF !important;
    border: 2px dashed #2563EB !important;
    border-radius: 10px !important;
}

/* Upload button */
section[data-testid="stSidebar"] [data-testid="stFileUploader"] button {
    background-color: #2563EB !important;
    color: white !important;
    font-weight: bold !important;
}

/* Supporting text */
section[data-testid="stSidebar"] [data-testid="stFileUploader"] small {
    color: #334155 !important;
}

</style>
""", unsafe_allow_html=True)
uploaded_file = st.sidebar.file_uploader("Upload a sales CSV", type=["csv"])
section_names = [
    "Overview",
    "Products",
    "Customers",
    "Regions & channels",
    "Data & exports",
]
selected_section = st.sidebar.radio("Dashboard section", section_names)
st.sidebar.divider()
st.sidebar.markdown("#### Refine the data")

if uploaded_file is None:
    st.sidebar.info("Showing the bundled synthetic demo data.")
    source_frame = load_demo_csv()
    data_source_label = "Synthetic demo dataset"
else:
    try:
        source_frame = pd.read_csv(uploaded_file)
    except (
        pd.errors.EmptyDataError,
        pd.errors.ParserError,
        UnicodeDecodeError,
    ) as error:
        st.error(f"Could not read the uploaded CSV: {error}")
        st.stop()
    data_source_label = uploaded_file.name

try:
    cleaned_data, cleaning_report = clean_sales_data(source_frame)
except DataValidationError as error:
    st.error(str(error))
    st.info("Review the required column names and values in the dataset guide.")
    st.stop()

st.markdown(
    """
    <section class="dashboard-hero">
      <p class="eyebrow">Business intelligence · Sales performance</p>
      <h1>Customer Sales Trend Analysis</h1>
      <p class="hero-copy">Explore revenue, product demand, customer behaviour and
      regional performance. Choose a section and refine the view using the sidebar.</p>
    </section>
    """,
    unsafe_allow_html=True,
)
st.caption(f"Data source: **{data_source_label}**")

with st.expander("Data preparation and quality summary"):
    quality_columns = st.columns(5)
    quality_columns[0].metric("Source rows", f"{cleaning_report.source_rows:,}")
    quality_columns[1].metric("Exact duplicates excluded", f"{cleaning_report.duplicate_rows:,}")
    quality_columns[2].metric("Invalid rows excluded", f"{cleaning_report.invalid_rows:,}")
    quality_columns[3].metric("Valid rows used", f"{cleaning_report.accepted_rows:,}")
    quality_columns[4].metric(
        "Revenue values recalculated",
        f"{cleaning_report.revenue_values_recalculated:,}",
    )
    st.caption(
        "Exact duplicate rows and rows with missing required fields, invalid dates, "
        "non-positive quantities, or negative/invalid prices are excluded and counted. "
        "Revenue is recalculated as quantity × unit price; supplied values that differ "
        "are replaced and counted."
    )

if st.sidebar.button("↺ Reset filters", width="stretch"):
    for filter_key in FILTER_KEYS:
        st.session_state.pop(filter_key, None)
    st.rerun()

min_date = cleaned_data["order_date"].min().date()
max_date = cleaned_data["order_date"].max().date()
selected_dates = st.sidebar.date_input(
    "Order date range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
    key="date_filter",
)
selected_products = st.sidebar.multiselect(
    "Products",
    sorted(cleaned_data["product"].unique()),
    key="product_filter",
    placeholder="All products",
)
selected_regions = st.sidebar.multiselect(
    "Regions",
    sorted(cleaned_data["region"].unique()),
    key="region_filter",
    placeholder="All regions",
)
selected_channels = st.sidebar.multiselect(
    "Sales channels",
    sorted(cleaned_data["sales_channel"].unique()),
    key="channel_filter",
    placeholder="All channels",
)
customer_query = st.sidebar.text_input(
    "Search customer",
    placeholder="Customer name or ID",
    key="customer_search",
)

if isinstance(selected_dates, (tuple, list)) and len(selected_dates) == 2:
    start_date, end_date = selected_dates
else:
    start_date = end_date = selected_dates

filtered_data = cleaned_data.loc[
    cleaned_data["order_date"].dt.date.between(start_date, end_date)
].copy()
if selected_products:
    filtered_data = filtered_data.loc[
        filtered_data["product"].isin(selected_products)
    ]
if selected_regions:
    filtered_data = filtered_data.loc[filtered_data["region"].isin(selected_regions)]
if selected_channels:
    filtered_data = filtered_data.loc[
        filtered_data["sales_channel"].isin(selected_channels)
    ]
if customer_query.strip():
    query = customer_query.strip().casefold()
    matching_customer = (
        filtered_data["customer_id"].str.casefold().str.contains(query, regex=False)
        | filtered_data["customer_name"].str.casefold().str.contains(query, regex=False)
    )
    filtered_data = filtered_data.loc[matching_customer]

st.sidebar.divider()
st.sidebar.caption(f"{len(filtered_data):,} of {len(cleaned_data):,} valid rows selected")

if filtered_data.empty:
    st.warning("No rows match the current filters. Adjust or reset the filters.")
    st.stop()

kpis = calculate_kpis(filtered_data)
monthly = monthly_sales(filtered_data)
products = grouped_sales(filtered_data, "product")
regions = grouped_sales(filtered_data, "region")
channels = grouped_sales(filtered_data, "sales_channel")
customers = customer_summary(filtered_data)
forecast = forecast_next_month(filtered_data)

metric_columns = st.columns(4)
metric_columns[0].metric("Total sales revenue", f"{kpis['revenue']:,.2f}")
metric_columns[1].metric("Total orders", f"{kpis['orders']:,}")
metric_columns[2].metric("Total customers", f"{kpis['customers']:,}")
metric_columns[3].metric("Average order value", f"{kpis['average_order_value']:,.2f}")
metric_columns = st.columns(4)
quantity_display = (
    f"{kpis['quantity']:,.0f}"
    if float(kpis["quantity"]).is_integer()
    else f"{kpis['quantity']:,.2f}"
)
metric_columns[0].metric("Products sold (quantity)", quantity_display)
metric_columns[1].metric("Highest-revenue product", str(kpis["top_product"] or "—"))
metric_columns[2].metric("Best-performing region", str(kpis["top_region"] or "—"))
growth = kpis["monthly_growth_pct"]
metric_columns[3].metric(
    "Latest month-over-month growth",
    f"{growth:+.1f}%" if growth is not None else "Not available",
)
st.caption(
    "Revenue values use the source dataset's units or currency; "
    "no currency is inferred or converted."
)

st.subheader("Business insights")
highest_month = monthly.loc[monthly["revenue"].idxmax()]
lowest_active_months = monthly.loc[monthly["revenue"].gt(0)]
lowest_month = (
    lowest_active_months.loc[lowest_active_months["revenue"].idxmin()]
    if not lowest_active_months.empty
    else None
)
top_customer = customers.iloc[0]
repeat_customers = int(customers["customer_type"].eq("Returning").sum())
insights = [
    f"**Product leader:** {products.iloc[0]['product']} generated "
    f"{products.iloc[0]['revenue']:,.2f} in selected-period revenue.",
    f"**Regional leader:** {regions.iloc[0]['region']} led with "
    f"{regions.iloc[0]['revenue']:,.2f}.",
    f"**Peak month:** {highest_month['month']:%B %Y} had revenue of "
    f"{highest_month['revenue']:,.2f}.",
    f"**Top customer:** {top_customer['customer_name']} "
    f"({top_customer['customer_id']}) contributed {top_customer['revenue']:,.2f}.",
    f"**Repeat behaviour:** {repeat_customers} of {len(customers)} selected customers "
    "placed more than one distinct order.",
]
if lowest_month is not None:
    insights.append(
        f"**Lowest active month:** {lowest_month['month']:%B %Y} recorded "
        f"{lowest_month['revenue']:,.2f}."
    )
if growth is not None:
    direction = "increased" if growth > 0 else "decreased" if growth < 0 else "was unchanged"
    insights.append(
        f"**Recent direction:** revenue {direction} by {abs(growth):.1f}% versus "
        "the previous calendar month in the filtered data."
    )
with st.container(border=True):
    insight_columns = st.columns(3)
    for index, insight in enumerate(insights):
        with insight_columns[index % len(insight_columns)]:
            st.markdown(insight)
st.info(
    "Business review prompts: investigate low-performing products or regions, "
    "and consider retention offers for repeat-purchase opportunities. These are "
    "recommendations to assess, not causal conclusions."
)

if selected_section == "Overview":
    st.subheader("Revenue performance")
    chart_column, distribution_column = st.columns([1.8, 1])
    with chart_column:
        st.plotly_chart(
            monthly_trend_chart(monthly, forecast),
            width="stretch",
            key="monthly_revenue_chart",
        )
        st.caption(
            "Solid line = actual filtered revenue. Dashed line = next-month estimate "
            "from a trailing three-month average; shown only when at least six "
            "calendar months are available."
        )
    with distribution_column:
        figure = revenue_histogram(filtered_data)
        st.pyplot(figure, width="stretch")
        plt.close(figure)

    st.markdown("#### Monthly detail")
    monthly_display = monthly.copy()
    monthly_display["month"] = monthly_display["month"].dt.strftime("%b %Y")
    monthly_display["growth_pct"] = monthly_display["growth_pct"].map(
        lambda value: "—" if pd.isna(value) else f"{value:+.1f}%"
    )
    st.dataframe(monthly_display, width="stretch", hide_index=True)
    if forecast is None:
        st.info(
            "Forecast unavailable: at least six calendar months of filtered sales "
            "are required. No forecast is inferred from shorter histories."
        )

if selected_section == "Products":
    st.subheader("Product performance")
    left, right = st.columns(2)
    with left:
        st.plotly_chart(
            bar_chart(products, "product", "revenue", title="Product revenue"),
            width="stretch",
            key="product_revenue_chart",
        )
    with right:
        st.plotly_chart(
            bar_chart(products, "product", "quantity", title="Product quantity sold"),
            width="stretch",
            key="product_quantity_chart",
        )
    if len(products) > 1:
        st.caption(
            f"Lowest-revenue product in the selected data: "
            f"{products.iloc[-1]['product']} "
            f"({products.iloc[-1]['revenue']:,.2f})."
        )
    st.dataframe(products, width="stretch", hide_index=True)

if selected_section == "Customers":
    st.subheader("Customer behaviour")
    left, right = st.columns([1.4, 1])
    with left:
        st.plotly_chart(
            bar_chart(
                customers.head(10),
                "customer_name",
                "revenue",
                title="Top 10 customers by revenue",
                horizontal=True,
            ),
            width="stretch",
            key="top_customers_chart",
        )
    with right:
        customer_mix = (
            customers.groupby("customer_type", as_index=False)
            .agg(customers=("customer_id", "count"))
        )
        st.plotly_chart(
            bar_chart(
                customer_mix,
                "customer_type",
                "customers",
                title="New / one-time vs returning customers",
            ),
            width="stretch",
            key="customer_repeat_chart",
        )
    st.dataframe(customers.head(10), width="stretch", hide_index=True)
    segments = rfm_segments(filtered_data)
    if segments is None:
        st.info("RFM segmentation is unavailable with fewer than three customers.")
    else:
        st.markdown("#### RFM customer segments")
        st.caption(
            "Relative 1–4 scores are based on this filtered dataset. Higher recency "
            "scores mean more recent activity; segment labels are descriptive, not "
            "predictive."
        )
        st.dataframe(
            segments[
                [
                    "customer_id",
                    "customer_name",
                    "recency_days",
                    "orders",
                    "revenue",
                    "rfm_score",
                    "segment",
                ]
            ],
            width="stretch",
            hide_index=True,
        )

if selected_section == "Regions & channels":
    st.subheader("Regional and channel performance")
    left, right = st.columns(2)
    with left:
        st.plotly_chart(
            bar_chart(regions, "region", "revenue", title="Revenue by region"),
            width="stretch",
            key="region_revenue_chart",
        )
    with right:
        st.plotly_chart(
            bar_chart(
                regions,
                "region",
                "orders",
                title="Unique orders by region",
            ),
            width="stretch",
            key="region_orders_chart",
        )
    st.markdown("#### Sales channel comparison")
    channel_left, channel_right = st.columns(2)
    with channel_left:
        st.plotly_chart(
            bar_chart(
                channels,
                "sales_channel",
                "revenue",
                title="Revenue by sales channel",
            ),
            width="stretch",
            key="channel_revenue_chart",
        )
    with channel_right:
        st.plotly_chart(
            bar_chart(
                channels,
                "sales_channel",
                "orders",
                title="Unique orders by channel",
            ),
            width="stretch",
            key="channel_orders_chart",
        )
    st.dataframe(regions, width="stretch", hide_index=True)
    st.dataframe(channels, width="stretch", hide_index=True)

if selected_section == "Data & exports":
    st.subheader("Data & exports")
    st.markdown("#### Filtered sales records")
    st.dataframe(filtered_data, width="stretch", hide_index=True)
    export_column, data_column = st.columns(2)
    with export_column:
        analysis_csv = build_analysis_export(filtered_data).to_csv(index=False).encode("utf-8")
        st.download_button(
            "Download analysis results",
            data=analysis_csv,
            file_name="sales_analysis_results.csv",
            mime="text/csv",
            width="stretch",
        )
    with data_column:
        filtered_csv = filtered_data.to_csv(index=False).encode("utf-8")
        st.download_button(
            "Download filtered dataset",
            data=filtered_csv,
            file_name="filtered_customer_sales.csv",
            mime="text/csv",
            width="stretch",
        )
    st.caption(
        "Downloads reflect the current filters. Analysis results contain KPI, "
        "monthly, product, regional, and channel revenue summaries."
    )

st.divider()
st.caption(
    "Customer Sales Trend Analysis · Historical summaries describe the selected "
    "records; any estimate is explicitly marked."
)

"""
TourismIQ India — Indian Tourism Analytics Dashboard
Run with: streamlit run app.py
"""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
import folium
from streamlit_folium import st_folium

# ----------------------------------------------------------------------
# PAGE CONFIG
# ----------------------------------------------------------------------
st.set_page_config(
    page_title="TourismIQ India",
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="expanded",
)

MONTH_ORDER = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
               "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

# Approximate coordinates for each destination (used for the India map)
DESTINATION_COORDS = {
    "Goa": (15.2993, 74.1240),
    "Puri": (19.8135, 85.8312),
    "Jaipur": (26.9124, 75.7873),
    "Udaipur": (24.5854, 73.7125),
    "Manali": (32.2432, 77.1892),
    "Shimla": (31.1048, 77.1734),
    "Srinagar": (34.0837, 74.7973),
    "Leh": (34.1526, 77.5771),
    "Kerala": (10.8505, 76.2711),
    "Munnar": (10.0889, 77.0595),
    "Ooty": (11.4102, 76.6950),
    "Coorg": (12.3375, 75.8069),
    "Varanasi": (25.3176, 82.9739),
    "Agra": (27.1767, 78.0081),
    "Delhi": (28.6139, 77.2090),
    "Mumbai": (19.0760, 72.8777),
    "Darjeeling": (27.0410, 88.2663),
    "Gangtok": (27.3389, 88.6065),
    "Shillong": (25.5788, 91.8933),
    "Rishikesh": (30.0869, 78.2676),
    "Andaman": (11.7401, 92.6586),
    "Amritsar": (31.6340, 74.8723),
    "Mysore": (12.2958, 76.6394),
    "Pondicherry": (11.9416, 79.8083),
    "Khajuraho": (24.8318, 79.9199),
    "Konark": (19.8876, 86.0945),
    "Ayodhya": (26.7999, 82.2000),
    "Tirupati": (13.6288, 79.4192),
}

CATEGORY_COLORS = {
    "Beach": "#00A6A6",
    "Hill Station": "#4C6EF5",
    "Heritage": "#E8590C",
    "Pilgrimage": "#9C36B5",
    "Adventure": "#2F9E44",
    "Backwaters": "#1098AD",
    "Cultural": "#F08C00",
}


# ----------------------------------------------------------------------
# DATA LOADING
# ----------------------------------------------------------------------
@st.cache_data
def load_data():
    df = pd.read_csv("tourism_data.csv", parse_dates=["date"])
    df["month"] = pd.Categorical(df["date"].dt.strftime("%b"), categories=MONTH_ORDER, ordered=True)
    return df


df = load_data()

# ----------------------------------------------------------------------
# STYLING
# ----------------------------------------------------------------------
st.markdown(
    """
    <style>
    .main > div {padding-top: 1.2rem;}
    .badge {
        display: inline-block;
        background-color: #FFF3BF;
        color: #7A5A00;
        border: 1px solid #F5CB42;
        padding: 2px 12px;
        border-radius: 12px;
        font-size: 0.75rem;
        font-weight: 600;
        letter-spacing: 0.03em;
    }
    .kpi-card {
        background: #FFFFFF;
        border: 1px solid #ECECEC;
        border-radius: 12px;
        padding: 18px 20px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.04);
    }
    .kpi-label {
        font-size: 0.80rem;
        color: #6B7280;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.03em;
    }
    .kpi-value {
        font-size: 1.6rem;
        font-weight: 700;
        color: #1A1A2E;
        margin-top: 4px;
    }
    .insight-box {
        background: #F1F3FF;
        border-left: 4px solid #4C6EF5;
        padding: 14px 18px;
        border-radius: 8px;
        margin-top: 10px;
        margin-bottom: 10px;
    }
    .data-notice {
        background: #FFF4E6;
        border-left: 4px solid #F08C00;
        padding: 10px 16px;
        border-radius: 8px;
        font-size: 0.85rem;
        color: #7A4A00;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ----------------------------------------------------------------------
# HEADER
# ----------------------------------------------------------------------
header_col1, header_col2 = st.columns([5, 1])
with header_col1:
    st.markdown("## 🧭 TourismIQ India")
    st.markdown("##### Indian Tourism Analytics Dashboard")
with header_col2:
    st.markdown("<br><span class='badge'>PROTOTYPE DATA</span>", unsafe_allow_html=True)

st.markdown(
    "<div class='data-notice'>This dashboard uses predefined demonstration data and does not "
    "represent official real-time tourism statistics.</div>",
    unsafe_allow_html=True,
)
st.write("")

# ----------------------------------------------------------------------
# SIDEBAR FILTERS
# ----------------------------------------------------------------------
st.sidebar.header("Filters")

destinations = sorted(df["destination"].unique())
states = sorted(df["state"].unique())

selected_destinations = st.sidebar.multiselect(
    "Destination", options=destinations, default=[]
)
selected_states = st.sidebar.multiselect(
    "State", options=states, default=[]
)
selected_months = st.sidebar.multiselect(
    "Month", options=MONTH_ORDER, default=[]
)

filtered_df = df.copy()
if selected_destinations:
    filtered_df = filtered_df[filtered_df["destination"].isin(selected_destinations)]
if selected_states:
    filtered_df = filtered_df[filtered_df["state"].isin(selected_states)]
if selected_months:
    filtered_df = filtered_df[filtered_df["month"].isin(selected_months)]

if filtered_df.empty:
    st.sidebar.warning("No data matches the selected filters. Showing full dataset instead.")
    filtered_df = df.copy()

st.sidebar.markdown("---")
st.sidebar.caption(f"Dataset: {df['destination'].nunique()} destinations · 12 months · {len(df)} records")

# ----------------------------------------------------------------------
# TABS / SECTIONS
# ----------------------------------------------------------------------
tab1, tab2, tab3, tab4 = st.tabs(
    ["📊 Overview", "📍 Destination Analysis", "📅 Seasonality", "🗺️ India Map"]
)

# ========================================================================
# 1. OVERVIEW
# ========================================================================
with tab1:
    total_visitors = int(filtered_df["tourist_visitors"].sum())
    most_visited = (
        filtered_df.groupby("destination")["tourist_visitors"].sum().idxmax()
    )
    best_month = (
        filtered_df.groupby("month", observed=True)["tourist_visitors"].sum().idxmax()
    )
    avg_visitors = int(filtered_df["tourist_visitors"].mean())

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.markdown(
            f"<div class='kpi-card'><div class='kpi-label'>Total Visitors</div>"
            f"<div class='kpi-value'>{total_visitors:,}</div></div>",
            unsafe_allow_html=True,
        )
    with k2:
        st.markdown(
            f"<div class='kpi-card'><div class='kpi-label'>Most Visited Destination</div>"
            f"<div class='kpi-value'>{most_visited}</div></div>",
            unsafe_allow_html=True,
        )
    with k3:
        st.markdown(
            f"<div class='kpi-card'><div class='kpi-label'>Best Tourism Month</div>"
            f"<div class='kpi-value'>{best_month}</div></div>",
            unsafe_allow_html=True,
        )
    with k4:
        st.markdown(
            f"<div class='kpi-card'><div class='kpi-label'>Avg Monthly Visitors</div>"
            f"<div class='kpi-value'>{avg_visitors:,}</div></div>",
            unsafe_allow_html=True,
        )

    st.write("")

    c1, c2 = st.columns(2)

    with c1:
        st.markdown("**Monthly Tourism Trend**")
        monthly_trend = (
            filtered_df.groupby("month", observed=True)["tourist_visitors"].sum().reindex(MONTH_ORDER)
        ).reset_index()
        fig_trend = px.line(
            monthly_trend, x="month", y="tourist_visitors", markers=True,
        )
        fig_trend.update_layout(
            xaxis_title="", yaxis_title="Total Visitors", height=340,
            margin=dict(l=10, r=10, t=10, b=10),
        )
        fig_trend.update_traces(line_color="#4C6EF5", line_width=3)
        st.plotly_chart(fig_trend, use_container_width=True)

    with c2:
        st.markdown("**Top 10 Destinations**")
        top10 = (
            filtered_df.groupby("destination")["tourist_visitors"]
            .sum()
            .sort_values(ascending=False)
            .head(10)
            .reset_index()
        )
        fig_top10 = px.bar(
            top10.sort_values("tourist_visitors"),
            x="tourist_visitors", y="destination", orientation="h",
            color_discrete_sequence=["#00A6A6"],
        )
        fig_top10.update_layout(
            xaxis_title="Total Visitors", yaxis_title="", height=340,
            margin=dict(l=10, r=10, t=10, b=10),
        )
        st.plotly_chart(fig_top10, use_container_width=True)

    c3, c4 = st.columns(2)

    with c3:
        st.markdown("**Tourism by Region**")
        region_data = (
            filtered_df.groupby("region")["tourist_visitors"].sum().sort_values(ascending=False).reset_index()
        )
        fig_region = px.bar(
            region_data, x="region", y="tourist_visitors",
            color_discrete_sequence=["#E8590C"],
        )
        fig_region.update_layout(
            xaxis_title="", yaxis_title="Total Visitors", height=320,
            margin=dict(l=10, r=10, t=10, b=10),
        )
        st.plotly_chart(fig_region, use_container_width=True)

    with c4:
        st.markdown("**Tourism Category Split**")
        cat_data = (
            filtered_df.groupby("tourism_category")["tourist_visitors"].sum().reset_index()
        )
        fig_donut = px.pie(
            cat_data, names="tourism_category", values="tourist_visitors", hole=0.55,
            color="tourism_category", color_discrete_map=CATEGORY_COLORS,
        )
        fig_donut.update_layout(height=320, margin=dict(l=10, r=10, t=10, b=10))
        st.plotly_chart(fig_donut, use_container_width=True)

    # Key Tourism Insight
    peak_row = (
        filtered_df.loc[filtered_df.groupby("destination")["tourist_visitors"].idxmax()]
    )
    top_overall = filtered_df.groupby("destination")["tourist_visitors"].sum().idxmax()
    top_overall_month = (
        filtered_df[filtered_df["destination"] == top_overall]
        .loc[lambda d: d["tourist_visitors"].idxmax()]["month"]
    )
    season_map = {
        "Dec": "winter", "Jan": "winter", "Feb": "winter",
        "Mar": "spring", "Apr": "summer", "May": "summer", "Jun": "summer",
        "Jul": "monsoon", "Aug": "monsoon", "Sep": "monsoon",
        "Oct": "post-monsoon", "Nov": "winter",
    }
    season_word = season_map.get(str(top_overall_month), "peak")
    st.markdown(
        f"<div class='insight-box'>💡 <b>Key Tourism Insight:</b> "
        f"{top_overall} records its highest tourism activity during the {season_word} season "
        f"(peaking in {top_overall_month}).</div>",
        unsafe_allow_html=True,
    )

# ========================================================================
# 2. DESTINATION ANALYSIS
# ========================================================================
with tab2:
    st.markdown("**Select a destination to explore its tourism profile**")
    chosen_dest = st.selectbox("Destination", options=destinations, index=destinations.index("Goa") if "Goa" in destinations else 0)

    dest_df = df[df["destination"] == chosen_dest].sort_values("date")

    dest_state = dest_df["state"].iloc[0]
    dest_region = dest_df["region"].iloc[0]
    dest_category = dest_df["tourism_category"].iloc[0]
    dest_total = int(dest_df["tourist_visitors"].sum())
    dest_avg = int(dest_df["tourist_visitors"].mean())
    dest_peak_month = dest_df.loc[dest_df["tourist_visitors"].idxmax(), "month"]

    info_cols = st.columns(6)
    labels = ["Destination", "State", "Category", "Total Visitors", "Avg Monthly Visitors", "Peak Month"]
    values = [chosen_dest, dest_state, dest_category, f"{dest_total:,}", f"{dest_avg:,}", str(dest_peak_month)]
    for col, label, value in zip(info_cols, labels, values):
        col.markdown(
            f"<div class='kpi-card'><div class='kpi-label'>{label}</div>"
            f"<div class='kpi-value' style='font-size:1.1rem'>{value}</div></div>",
            unsafe_allow_html=True,
        )

    st.write("")

    d1, d2 = st.columns(2)
    with d1:
        st.markdown("**Monthly Visitor Trend**")
        fig_dest_trend = px.line(
            dest_df, x="month", y="tourist_visitors", markers=True,
        )
        fig_dest_trend.update_traces(line_color="#4C6EF5", line_width=3)
        fig_dest_trend.update_layout(
            xaxis_title="", yaxis_title="Visitors", height=340,
            margin=dict(l=10, r=10, t=10, b=10),
        )
        st.plotly_chart(fig_dest_trend, use_container_width=True)

    with d2:
        st.markdown("**Domestic vs International Visitors**")
        fig_dvi = go.Figure()
        fig_dvi.add_trace(go.Bar(x=dest_df["month"], y=dest_df["domestic_visitors"], name="Domestic", marker_color="#00A6A6"))
        fig_dvi.add_trace(go.Bar(x=dest_df["month"], y=dest_df["international_visitors"], name="International", marker_color="#E8590C"))
        fig_dvi.update_layout(
            barmode="stack", xaxis_title="", yaxis_title="Visitors", height=340,
            margin=dict(l=10, r=10, t=10, b=10),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        )
        st.plotly_chart(fig_dvi, use_container_width=True)

    st.markdown("**Search Interest Over the Year**")
    fig_search = px.area(
        dest_df, x="month", y="search_interest",
        color_discrete_sequence=["#9C36B5"],
    )
    fig_search.update_layout(
        xaxis_title="", yaxis_title="Search Interest (0-100)", height=300,
        margin=dict(l=10, r=10, t=10, b=10),
    )
    st.plotly_chart(fig_search, use_container_width=True)

    season_word = season_map = {
        "Dec": "winter", "Jan": "winter", "Feb": "winter",
        "Mar": "spring", "Apr": "summer", "May": "summer", "Jun": "summer",
        "Jul": "monsoon", "Aug": "monsoon", "Sep": "monsoon",
        "Oct": "post-monsoon", "Nov": "winter",
    }.get(str(dest_peak_month), "peak")

    st.markdown(
        f"<div class='insight-box'>💡 <b>Tourism Insight:</b> "
        f"{chosen_dest} reaches its highest tourism activity in {dest_peak_month}, "
        f"typical of {season_word}-season demand for a {dest_category.lower()} destination.</div>",
        unsafe_allow_html=True,
    )

# ========================================================================
# 3. SEASONALITY
# ========================================================================
with tab3:
    st.markdown("**Tourist Visitors Heatmap — Destinations vs Months**")

    pivot = df.pivot_table(
        index="destination", columns="month", values="tourist_visitors",
        aggfunc="sum", observed=True,
    ).reindex(columns=MONTH_ORDER)

    # order destinations by total visitors for a cleaner heatmap
    order = pivot.sum(axis=1).sort_values(ascending=False).index
    pivot = pivot.loc[order]

    fig_heat = px.imshow(
        pivot, aspect="auto", color_continuous_scale="YlOrRd",
        labels=dict(color="Visitors"),
    )
    fig_heat.update_layout(height=650, margin=dict(l=10, r=10, t=10, b=10))
    st.plotly_chart(fig_heat, use_container_width=True)

    st.markdown("---")

    sel_month = st.selectbox("Select a month", options=MONTH_ORDER, index=0)
    st.markdown(f"**Most Visited Destinations in {sel_month}**")

    month_df = (
        df[df["month"] == sel_month]
        .groupby("destination")["tourist_visitors"]
        .sum()
        .sort_values(ascending=False)
        .head(5)
        .reset_index()
    )
    fig_month_top5 = px.bar(
        month_df.sort_values("tourist_visitors"),
        x="tourist_visitors", y="destination", orientation="h",
        color_discrete_sequence=["#F08C00"],
        text="tourist_visitors",
    )
    fig_month_top5.update_traces(texttemplate="%{text:,}", textposition="outside")
    fig_month_top5.update_layout(
        xaxis_title="Visitors", yaxis_title="", height=320,
        margin=dict(l=10, r=10, t=10, b=40),
    )
    st.plotly_chart(fig_month_top5, use_container_width=True)

# ========================================================================
# 4. INDIA MAP
# ========================================================================
with tab4:
    st.markdown("**Interactive India Tourism Map** — click a marker for details")

    totals = (
        df.groupby(["destination", "state", "tourism_category"])["tourist_visitors"]
        .sum()
        .reset_index()
    )
    peak_idx = df.groupby("destination")["tourist_visitors"].idxmax()
    peak_months = df.loc[peak_idx, ["destination", "month"]].rename(columns={"month": "peak_month"})
    map_summary = totals.merge(peak_months, on="destination")

    m = folium.Map(location=[22.5, 80.0], zoom_start=5, tiles="CartoDB positron")

    for _, row in map_summary.iterrows():
        dest = row["destination"]
        if dest not in DESTINATION_COORDS:
            continue
        lat, lon = DESTINATION_COORDS[dest]
        color = CATEGORY_COLORS.get(row["tourism_category"], "#4C6EF5")

        popup_html = (
            f"<b>{dest}</b><br>"
            f"State: {row['state']}<br>"
            f"Category: {row['tourism_category']}<br>"
            f"Total Visitors: {int(row['tourist_visitors']):,}<br>"
            f"Peak Month: {row['peak_month']}"
        )

        folium.CircleMarker(
            location=[lat, lon],
            radius=7,
            color=color,
            fill=True,
            fill_color=color,
            fill_opacity=0.85,
            popup=folium.Popup(popup_html, max_width=250),
            tooltip=dest,
        ).add_to(m)

    st_folium(m, use_container_width=True, height=560, returned_objects=[])

    st.caption("Marker color represents tourism category. Click a marker to view destination details.")

# ----------------------------------------------------------------------
# FOOTER
# ----------------------------------------------------------------------
st.markdown("---")
st.caption("TourismIQ India — Prototype dashboard built with Streamlit, Pandas, Plotly & Folium.")

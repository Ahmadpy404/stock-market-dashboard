import pandas as pd
import numpy as np
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px

# ---------------------------------------------------------------
# PAGE CONFIG
# ---------------------------------------------------------------
st.set_page_config(
    page_title="US Stock Market Analysis",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------
# STYLING
# ---------------------------------------------------------------
st.markdown("""
    <style>
    .main { background-color: #0e1117; }
    .metric-card {
        background-color: #1c1f26;
        border-radius: 12px;
        padding: 18px;
        border: 1px solid #2a2e37;
    }
    h1, h2, h3 { font-family: 'Trebuchet MS', sans-serif; }
    </style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------
# DATA LOADING & CLEANING
# ---------------------------------------------------------------
ASSETS = [
    "Nasdaq_100", "S&P_500", "Apple", "Tesla", "Microsoft", "Google",
    "Nvidia", "Berkshire", "Netflix", "Amazon", "Meta",
    "Bitcoin", "Ethereum", "Gold", "Silver", "Platinum", "Copper",
    "Crude_oil", "Natural_Gas",
]

STOCK_ASSETS = ["Nasdaq_100", "S&P_500", "Apple", "Tesla", "Microsoft", "Google",
                "Nvidia", "Berkshire", "Netflix", "Amazon", "Meta"]
COMMODITY_CRYPTO = ["Bitcoin", "Ethereum", "Gold", "Silver", "Platinum", "Copper",
                     "Crude_oil", "Natural_Gas"]

COLORS = px.colors.qualitative.Set2 + px.colors.qualitative.Set3


@st.cache_data
def load_data(path="US_Stock_Data.csv"):
    df = pd.read_csv(path)
    df = df.drop(columns=[c for c in df.columns if "Unnamed" in c], errors="ignore")

    df["Date"] = pd.to_datetime(df["Date"], format="mixed", dayfirst=True)

    price_cols = [c for c in df.columns if c.endswith("_Price")]
    for col in price_cols:
        if df[col].dtype != "float64":
            df[col] = df[col].astype(str).str.replace(",", "", regex=False)
            df[col] = pd.to_numeric(df[col], errors="coerce")

    vol_cols = [c for c in df.columns if c.endswith("_Vol.")]
    for col in vol_cols:
        if df[col].dtype != "float64":
            df[col] = df[col].astype(str).str.replace(",", "", regex=False)
            df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.sort_values("Date").reset_index(drop=True)

    # only drop rows where ALL price columns are NaN (keep partial data)
    df = df.dropna(subset=price_cols, how="all").reset_index(drop=True)

    # forward-fill small gaps so moving averages / returns stay smooth
    df[price_cols] = df[price_cols].ffill()

    for asset in ASSETS:
        col = f"{asset}_Price"
        if col in df.columns:
            df[f"{asset}_7davg"] = df[col].rolling(7).mean()
            df[f"{asset}_30davg"] = df[col].rolling(30).mean()
            df[f"{asset}_daily_return"] = df[col].pct_change()

    return df


df = load_data()
min_date, max_date = df["Date"].min(), df["Date"].max()

# ---------------------------------------------------------------
# SIDEBAR
# ---------------------------------------------------------------
st.sidebar.title("📊 Controls")
st.sidebar.markdown("Explore price action, volatility & correlations across major US stocks, indices, and commodities.")

date_range = st.sidebar.date_input(
    "Date range",
    value=(min_date.date(), max_date.date()),
    min_value=min_date.date(),
    max_value=max_date.date(),
)
if isinstance(date_range, tuple) and len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date, end_date = min_date.date(), max_date.date()

mask = (df["Date"].dt.date >= start_date) & (df["Date"].dt.date <= end_date)
fdf = df.loc[mask].copy()

st.sidebar.markdown("---")
category = st.sidebar.radio("Asset category", ["Stocks & Indices", "Commodities & Crypto"])
asset_pool = STOCK_ASSETS if category == "Stocks & Indices" else COMMODITY_CRYPTO

primary_asset = st.sidebar.selectbox("Primary asset (for trend & MA chart)", asset_pool, index=asset_pool.index("Apple") if "Apple" in asset_pool else 0)

compare_assets = st.sidebar.multiselect(
    "Assets to compare / correlate",
    asset_pool,
    default=asset_pool[:5],
)

st.sidebar.markdown("---")
st.sidebar.caption("Built with pandas, NumPy & Plotly · Data: daily close prices")

# ---------------------------------------------------------------
# HEADER
# ---------------------------------------------------------------
st.title("📈 US Stock Market Analysis Dashboard")
st.markdown(
    "An interactive look at price trends, moving averages, daily volatility, "
    "and cross-asset correlation for major US stocks, indices, and commodities."
)

# ---------------------------------------------------------------
# TOP-LEVEL METRICS
# ---------------------------------------------------------------
col1, col2, col3, col4 = st.columns(4)

latest = fdf.dropna(subset=[f"{primary_asset}_Price"]).iloc[-1] if not fdf.empty else None
first = fdf.dropna(subset=[f"{primary_asset}_Price"]).iloc[0] if not fdf.empty else None

if latest is not None and first is not None:
    price_now = latest[f"{primary_asset}_Price"]
    price_then = first[f"{primary_asset}_Price"]
    pct_change = ((price_now - price_then) / price_then) * 100
    daily_vol = fdf[f"{primary_asset}_daily_return"].std() * 100
    avg_ret = fdf[f"{primary_asset}_daily_return"].mean() * 100

    with col1:
        st.metric(f"{primary_asset} latest price", f"${price_now:,.2f}")
    with col2:
        st.metric("Change over period", f"{pct_change:+.2f}%")
    with col3:
        st.metric("Daily volatility (std dev)", f"{daily_vol:.2f}%")
    with col4:
        st.metric("Avg daily return", f"{avg_ret:+.3f}%")

st.markdown("---")

# ---------------------------------------------------------------
# PRICE + MOVING AVERAGE CHART
# ---------------------------------------------------------------
st.subheader(f"💹 {primary_asset} Price with Moving Averages")

fig_ma = go.Figure()
fig_ma.add_trace(go.Scatter(x=fdf["Date"], y=fdf[f"{primary_asset}_Price"],
                             name=f"{primary_asset} Price", line=dict(color="#5DA9E9", width=1.6)))
fig_ma.add_trace(go.Scatter(x=fdf["Date"], y=fdf[f"{primary_asset}_7davg"],
                             name="7-Day MA", line=dict(color="#F2A65A", width=1.6, dash="dot")))
fig_ma.add_trace(go.Scatter(x=fdf["Date"], y=fdf[f"{primary_asset}_30davg"],
                             name="30-Day MA", line=dict(color="#E84855", width=1.8)))
fig_ma.update_layout(
    height=440,
    template="plotly_dark",
    hovermode="x unified",
    legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
    margin=dict(l=10, r=10, t=30, b=10),
    yaxis_title="Price (USD)",
)
st.plotly_chart(fig_ma, use_container_width=True)

# ---------------------------------------------------------------
# NORMALIZED COMPARISON CHART
# ---------------------------------------------------------------
st.subheader("📊 Normalized Price Comparison")
st.caption("All selected assets rebased to 100 at the start of the period, so relative performance is directly comparable.")

if compare_assets:
    fig_norm = go.Figure()
    for i, asset in enumerate(compare_assets):
        series = fdf[f"{asset}_Price"].dropna()
        if series.empty:
            continue
        base = series.iloc[0]
        normalized = (fdf[f"{asset}_Price"] / base) * 100
        fig_norm.add_trace(go.Scatter(
            x=fdf["Date"], y=normalized, name=asset,
            line=dict(color=COLORS[i % len(COLORS)], width=1.8)
        ))
    fig_norm.update_layout(
        height=440,
        template="plotly_dark",
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
        margin=dict(l=10, r=10, t=30, b=10),
        yaxis_title="Indexed Value (Start = 100)",
    )
    st.plotly_chart(fig_norm, use_container_width=True)
else:
    st.info("Select at least one asset from the sidebar to compare.")

# ---------------------------------------------------------------
# VOLATILITY BAR CHART
# ---------------------------------------------------------------
st.subheader("⚡ Volatility Comparison (Daily Returns Std Dev)")

if compare_assets:
    vol_data = []
    for asset in compare_assets:
        ret = fdf[f"{asset}_daily_return"].dropna()
        if not ret.empty:
            vol_data.append({"Asset": asset, "Volatility (%)": ret.std() * 100})
    vol_df = pd.DataFrame(vol_data).sort_values("Volatility (%)", ascending=False)

    fig_vol = px.bar(
        vol_df, x="Asset", y="Volatility (%)", color="Asset",
        color_discrete_sequence=COLORS, text_auto=".2f",
    )
    fig_vol.update_layout(
        height=380, template="plotly_dark", showlegend=False,
        margin=dict(l=10, r=10, t=20, b=10),
    )
    st.plotly_chart(fig_vol, use_container_width=True)

# ---------------------------------------------------------------
# CORRELATION HEATMAP
# ---------------------------------------------------------------
st.subheader("🔗 Correlation Heatmap")
st.caption("Pearson correlation of daily closing prices across selected assets.")

if len(compare_assets) >= 2:
    price_cols = [f"{a}_Price" for a in compare_assets]
    corr = fdf[price_cols].corr()
    corr.columns = compare_assets
    corr.index = compare_assets

    fig_heat = px.imshow(
        corr, text_auto=".2f", color_continuous_scale="RdBu_r",
        zmin=-1, zmax=1, aspect="auto",
    )
    fig_heat.update_layout(
        height=480, template="plotly_dark",
        margin=dict(l=10, r=10, t=20, b=10),
    )
    st.plotly_chart(fig_heat, use_container_width=True)
else:
    st.info("Select at least 2 assets to view correlation heatmap.")

# ---------------------------------------------------------------
# DAILY RETURNS DISTRIBUTION
# ---------------------------------------------------------------
st.subheader(f"📉 {primary_asset} Daily Returns Distribution")

fig_hist = px.histogram(
    fdf, x=f"{primary_asset}_daily_return", nbins=60,
    color_discrete_sequence=["#5DA9E9"],
)
fig_hist.update_layout(
    height=360, template="plotly_dark",
    xaxis_title="Daily Return", yaxis_title="Frequency",
    margin=dict(l=10, r=10, t=20, b=10),
)
st.plotly_chart(fig_hist, use_container_width=True)

# ---------------------------------------------------------------
# RAW DATA
# ---------------------------------------------------------------
with st.expander("🔍 View underlying data"):
    show_cols = ["Date"] + [f"{a}_Price" for a in compare_assets if f"{a}_Price" in fdf.columns]
    st.dataframe(fdf[show_cols].reset_index(drop=True), use_container_width=True)

st.markdown("---")
st.caption("Built by Ahmad · pandas, NumPy, Plotly & Streamlit")

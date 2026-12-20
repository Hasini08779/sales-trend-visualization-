"""
Sales Trend Dashboard (Streamlit)
Run with:  streamlit run dashboard/app.py
Shows the sales trend with filters for year, region and category.
"""
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Sales Trend Dashboard", layout="wide")
st.title("📈 Sales Trend Dashboard")

# ---- Load clean data ----
@st.cache_data
def load_data():
    return pd.read_csv("data/sales_data_clean.csv", parse_dates=["Order Date"])

df = load_data()

# ---- Sidebar filters ----
st.sidebar.header("Filters")
years = st.sidebar.multiselect("Year", sorted(df["Year"].unique()), default=sorted(df["Year"].unique()))
regions = st.sidebar.multiselect("Region", sorted(df["Region"].unique()), default=sorted(df["Region"].unique()))
cats = st.sidebar.multiselect("Category", sorted(df["Category"].unique()), default=sorted(df["Category"].unique()))

f = df[df["Year"].isin(years) & df["Region"].isin(regions) & df["Category"].isin(cats)]
if f.empty:
    st.warning("No data for the selected filters.")
    st.stop()

# ---- KPI cards ----
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Sales", f"₹{f['Sales'].sum()/1e7:.2f} Cr")
c2.metric("Total Profit", f"₹{f['Profit'].sum()/1e7:.2f} Cr")
c3.metric("Orders", f"{f['Order ID'].nunique():,}")
c4.metric("Profit Margin", f"{f['Profit'].sum()/f['Sales'].sum()*100:.1f}%")

# ---- Monthly trend ----
monthly = f.groupby(f["Order Date"].dt.to_period("M"))["Sales"].sum().reset_index()
monthly["Order Date"] = monthly["Order Date"].dt.to_timestamp()
monthly["3M Moving Avg"] = monthly["Sales"].rolling(3).mean()
fig = px.line(monthly, x="Order Date", y=["Sales", "3M Moving Avg"], title="Monthly Sales Trend")
st.plotly_chart(fig, use_container_width=True)

# ---- Two charts side by side ----
left, right = st.columns(2)
cat = f.groupby(["Year", "Category"])["Sales"].sum().reset_index()
left.plotly_chart(px.bar(cat, x="Year", y="Sales", color="Category", barmode="group",
                         title="Yearly Sales by Category"), use_container_width=True)
reg = f.groupby("Region")["Sales"].sum().reset_index()
right.plotly_chart(px.pie(reg, names="Region", values="Sales", title="Sales Share by Region"),
                   use_container_width=True)

# ---- Top products ----
top = f.groupby("Product")["Sales"].sum().nlargest(10).reset_index()
st.plotly_chart(px.bar(top, x="Sales", y="Product", orientation="h",
                       title="Top 10 Products").update_yaxes(autorange="reversed"),
                use_container_width=True)

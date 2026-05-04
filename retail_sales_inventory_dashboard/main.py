import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from io import StringIO

st.set_page_config(page_title="Retail Sales & Inventory Dashboard", layout="wide")

st.title("Retail Sales & Inventory Dashboard")
st.caption("Analytics, Dashboard and Business Insights")

@st.cache_data
def load_sample_data():
    data = {
        "Date": pd.date_range(start="2025-01-01", periods=60, freq="D").tolist() * 5,
        "Store_ID": (["S001"] * 60 + ["S002"] * 60 +  ["S003"] * 60 + ["S004"] * 60 + ["S005"] * 60),
        "Product_ID": [f"P{100 + (i % 12)}" for i in range(300)],
        "Category": (["Electronics", "Clothing", "Books", "Grocery", "Home Decor"] * 60),
        "Units_Sold": [(i % 15) + 1 for i in range(300)],
        "Inventory_Level": [120- (i % 40) * 2 for i in range(300)],
        "Price": [round(10 + (i % 12) * 15 + ((i % 5) *2), 2) for i in range(300)],
        "Discount": [round((i % 5) * 0.05, 2) for i in range(300)],
        "Region": (["East", "West", "South", "North", "Central"] * 60),
    }

    df = pd.DataFrame(data)
    df["Date"] = pd.to_datetime(df["Date"])
    df["Revenue"] = df["Units_Sold"] * df["Price"] * (1-df["Discount"])
    return df


def prepare_data(df):
    df = df.copy()
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    numeric_cols = ["Units_Sold", "Inventory_Level", "Price", "Discount"]
    for col in numeric_cols:
        df[col]  = pd.to_numeric(df[col], errors="coerce")
    df = df.dropna(subset=["Date", "Units_Sold", "Inventory_Level", "Price", "Discount"])
    df["Revenue"] = df["Units_Sold"] * df["Price"] * (1-df["Discount"])
    return df

def convert_df_to_csv(df):
    return df.to_csv(index=False).encode("utf-8")

st.sidebar.header("Data Source")

uploaded_file  = st.sidebar.file_uploader("Upload retail CSV file", type=["csv"])

if uploaded_file is not None:
    df = pd.read_csv(uploaded_file)
    st.sidebar.success("CSV upload successfully")
else:
    df = load_sample_data()
    st.sidebar.info("Using built-in sample dataset")

df = prepare_data(df)

required_cols = ["Date","Store_ID","Product_ID","Category","Units_Sold","Inventory_Level","Price","Discount","Region"]
missing_cols = [col for col in required_cols if col not in df.columns]

if missing_cols:
    st.error(f"Missing required columns: {missing_cols}")
    st.stop()

st.sidebar.header("Filters")

stores = st.sidebar.multiselect("Select Store(s)", sorted(df["Store_ID"].unique()),
default=sorted(df["Store_ID"].unique()))

categories = st.sidebar.multiselect("Select Category(s)", sorted(df["Category"].unique()),
default=sorted(df["Category"].unique()))

regions = st.sidebar.multiselect("Select Region(s)", sorted(df["Region"].unique()),
default=sorted(df["Region"].unique()))

min_date = df["Date"].min().date()
max_date = df["Date"].max().date()

date_range = st.sidebar.date_input("Select Date Range", [min_date, max_date])

low_stock_threshold = st.sidebar.slider("Low Stock Threshold", min_value=5, max_value=100, value=20)

filtered_df = df[
    (df["Store_ID"].isin(stores)) & 
    (df["Category"].isin(categories)) &
    (df["Region"].isin(regions))
].copy()

if len(date_range) == 2:
    start_date, end_date = pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1])
    filtered_df = filtered_df[
        (filtered_df["Date"] >= start_date) &
        (filtered_df["Date"] <= end_date)
    ]

if filtered_df.empty:
    st.warning("No data available for the selected filters.")
    st.stop()


total_revenue = filtered_df["Revenue"].sum()
total_units = filtered_df["Units_Sold"].sum()
avg_discounts = filtered_df["Discount"].mean()
low_stock_count = (filtered_df["Inventory_Level"] < low_stock_threshold).sum()
avg_price = filtered_df["Price"].mean()
num_products = filtered_df["Product_ID"].nunique()

st.subheader("Key Performance Indicators")
k1, k2, k3, k4, k5, k6 = st.columns(6)

k1.metric("Total Revenue", f"${total_revenue:,.2f}")
k2.metric("Units Sold", f"{total_units:,}")
k3.metric("Avg Discount", f"{avg_discounts:.2%}")
k4.metric("Low Stock Items", f"{low_stock_count}")
k5.metric("Avg Price", f"${avg_price:,.2f}")
k6.metric("Unique Products", f"{num_products}")

kpi_summary = pd.DataFrame({
    "Metric": ["Total Revenue", "Units Sold", "Average Discount", "Low Stock Items", "Average Price", "Unique Products"],
    "Value": [total_revenue, total_units, avg_discounts, low_stock_count, avg_price, num_products]
})

st.download_button(
    label="Download KPI Summary CSV",
    data=convert_df_to_csv(kpi_summary),
    file_name="kpi_summary.csv",
    mime="text/csv"
)

col_left, col_right = st.columns(2)

with col_left:
    st.subheader("Revenue Trend Over Time")
    revenue_trend = filtered_df.groupby("Date")["Revenue"].sum().sort_index()

    fig1, ax1 = plt.subplots(figsize=(8, 4))
    ax1.plot(revenue_trend, revenue_trend.values)
    ax1.set_xlabel("Date")
    ax1.set_ylabel("Revenue")
    ax1.set_title("Revenue Over Time")
    plt.xticks(rotation=45)
    st.pyplot(fig1)

with col_right:
    st.subheader("Revenue by Category")
    category_revenue = filtered_df.groupby("Category")["Revenue"].sum().sort_values(ascending=False)

    fig2, ax2 = plt.subplots(figsize=(8,4))
    ax2.bar(category_revenue.index, category_revenue.values)
    ax2.set_ylabel("Revenue")
    ax2.set_xlabel("Category")
    ax2.set_title("Category Revenue")
    plt.xticks(rotation=45)
    st.pyplot(fig2)

col_left2, col_right2 = st.columns(2)

with col_left2:
    st.subheader("Revenue by Region")
    region_revenue = filtered_df.groupby("Region")["Revenue"].sum().sort_values(ascending=False)
    fig3, ax3 = plt.subplots(figsize=(8, 4))
    ax3.bar(region_revenue.index, region_revenue.values)
    ax3.set_xlabel("Region")
    ax3.set_ylabel("Revenue")
    ax3.set_title("Regional Revenue")
    st.pyplot(fig3)

with col_right2:
    st.subheader("Units Sold by Store")
    store_units = filtered_df.groupby("Store_ID")["Units_Sold"].sum().sort_values(ascending=False)

    fig4, ax4 = plt.subplots(figsize=(8,4))
    ax4.bar(store_units.index, store_units.values)
    ax4.set_xlabel("Store")
    ax4.set_ylabel("Units Sold")
    ax4.set_title("Store Performance")
    st.pyplot(fig4)


st.subheader("Top 10 Products by Revenue")
top_products = (
    filtered_df.groupby("Product_ID", as_index=False)
    .agg({
        "Revenue":"sum",
        "Units_Sold" :"sum",
        "Inventory_Level":"mean",
        "Category":"first"
    })
    .sort_values("Revenue", ascending=False)
    .head(10)
)

st.dataframe(top_products, use_container_width=True)

st.subheader("Low Inventory Alert")
low_inventory_df = filtered_df[filtered_df["Inventory_Level"] < low_stock_threshold].sort_values("Inventory_Level")

if low_inventory_df.empty:
    st.success("No products are below the selected low stock threshold.")
else:
    st.dataframe(low_inventory_df, use_container_width=True)

st.subheader("Filtered Dataset Preview")
st.dataframe(filtered_df, use_container_width=True)

st.download_button(
    label="Download Filter Data CSV",
    data=convert_df_to_csv(filtered_df),
    file_name="retail_data.csv",
    mime="text/csv"
)
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

st.set_page_config(page_title="Retail KPI Dashboard Plus", layout="wide")

@st.cache_data
def load_data(file):
    df = pd.read_csv(file)
    df["Date"] = pd.to_datetime(df["Date"])
    df["Revenue"] =df["Units_Sold"] * df["Price"]


def format_currency(value):
    return f"${value:,.2f}"

st.title("Retail KPI & Operations Dashboard Plus")
st.markdown("Monitor sales, inventory, categories, and store performance in one dashboard.")

uploaded_file = st.file_uploader("Upload retail CSV file", type=["csv"])

if uploaded_file is not None:
    df = load_data(uploaded_file)
else:
    st.info("Using sample dataset. Upload your own CSV anytime.")
    sample_data = pd.DataFrame({
        "Date" : pd.to_datetime([
            "2024-01-01","2024-01-02","2024-01-03","2024-01-04","2024-01-05",
            "2024-01-06","2024-01-07","2024-01-08","2024-01-09","2024-01-10",
        ]),
        "Store": ["Store A","Store B","Store C","Store B","Store C", 
                 "Store B","Store C","Store A","Store B","Store A"],
        "Region": ["East","West","North","South","North",
                   "West","East","South","East","North"],
        "Category": ["Electronics","Clothing","Grocery","Electronics","Home Decor",
                     "Grocery","Clothing","Electronics","Home Decor","Grocery"],
        "Product": ["Laptop","Jacket","Rice","Phone","Lamp","Shoes","Milk","Tablet","Chair","T-Shirt"],
        "Units_Sold": [5,20,50,15,10,25,40,8,12,30],
        "Price": [1200,80,25,900,60,100,5,700,140,25],
        "Inventory": [50,200,300,100,80,150,200,60,45,180]
    })

    df = sample_data.copy()
    df["Revenue"] = df["Units_Sold"] * df["Price"]

st.sidebar.header("Filters")

min_date = df["Date"].min()
max_date = df["Date"].max()

date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date.date(), max_date.date()),
    min_value=min_date.date(),
    max_value=max_date.date()
)

if len(date_range) == 2:
    start_date, end_date = pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1])
else:
    start_date, end_date = min_date, max_date

regions = st.sidebar.multiselect(
    "Select Region",
    options=sorted(df["Region"].unique()),
    default=sorted(df["Region"].unique())
)

stores = st.sidebar.multiselect(
    "Select Store",
    options=sorted(df["Store"].unique()),
    default=sorted(df["Store"].unique())
)

categories = st.sidebar.multiselect(
    "Select Category",
    options=sorted(df["Category"].unique()),
    default=sorted(df["Category"].unique())
)

filtered_df = df[
    (df["Date"] >= start_date) &
    (df["Date"] <= end_date) &
    (df["Region"].isin(regions)) &
    (df["Store"].isin(stores)) &
    (df["Category"].isin(categories))
].copy()

if filtered_df.empty:
    st.warning("No data available for the selected filters.")
    st.stop()


total_revenue = filtered_df["Revenue"].sum()
total_units = filtered_df["Units_Sold"].sum()
avg_price = filtered_df["Price"].mean()
avg_inventory = filtered_df["Inventory"].mean()

low_stock_count = filtered_df[filtered_df["Inventory"] < 50].shape[0]

col1,col2,col3,col4,col5 = st.columns(5)
col1.metric("Total Revenue", format_currency(total_revenue))
col2.metric("Units Sold", f"{total_units:,}")
col3.metric("Avg Price", format_currency(avg_price))
col4.metric("Avg Inventory", f"{avg_inventory:,.0f}")
col5.metric("Low Stock Items", f"{low_stock_count}")

tab1, tab2, tab3, tab4 = st.tabs(["Overview", "Category Analysis","Store Performance","Data"])

with tab1:
    st.subheader("📈 Revenue Trend Over Time")
    revenue_trend = filtered_df.groupby("Date")["Revenue"].sum()

    fig1,ax1 = plt.subplots(figsize=(10,4))
    ax1.plot(revenue_trend.index,revenue_trend.values, marker="o")
    ax1.set_xlabel("Date")
    ax1.set_ylabel("Revenue")
    ax1.set_title("Revenue Trend")
    plt.xticks(rotation=45)
    st.pyplot(fig1)

    st.subheader("🌎 Revenue by Region")
    region_revenue = filtered_df.groupby("Region")["Revenue"].sum().sort_values(ascending=False)

    fig2, ax2 = plt.subplots(figsize=(8,4))
    region_revenue.plot(kind="bar", ax=ax2)
    ax2.set_xlabel("Region")
    ax2.set_ylabel("Revenue")
    ax2.set_title("Revenue by Region")
    st.pyplot(fig2)

    st.subheader("📦 Inventory vs Units Sold")
    fig3, ax3 = plt.subplots(figsize=(8,4))
    ax3.scatter(filtered_df["Inventory"], filtered_df["Units_Sold"])
    ax3.set_xlabel("Inventory")
    ax3.set_ylabel("Units Sold")
    ax3.set_title("Inventory vs Units Sold")
    st.pyplot(fig3)

with tab2:
    st.subheader("📊 Revenue by Category")
    category_revenue = filtered_df.groupby("Category")["Revenue"].sum().sort_values(ascending=False)
    fig4, ax4 = plt.subplots(figsize=(8, 4))
    category_revenue.plot(kind="bar", ax=ax4)
    ax4.set_xlabel("Category")
    ax4.set_ylabel("Revenue")
    ax4.set_title("Category Revenue")
    st.pyplot(fig4)

    st.subheader("🥧 Category Revenue Share")
    fig5, ax5 = plt.subplots(figsize=(6, 6))
    category_revenue.plot(kind="pie", autopct="%1.1f%%", ax=ax5)
    ax5.set_ylabel("")
    st.pyplot(fig5)

    st.subheader("🏆 Top Products by Revenue")
    top_products = (
        filtered_df.groupby("Product", as_index=False)["Revenue"]
        .sum()
        .sort_values(by="Revenue", ascending=False)
        .head(10)
    )
    st.dataframe(top_products, use_container_width=True)

with tab3:
    st.subheader("🏪 Store Performance Summary")
    store_summary= (
        filtered_df.groupby("Store", as_index=False)
        .agg(
            Revenue=("Revenue", "sum"),
            Units_Sold=("Units_Sold", "sum"),
            Avg_Price=("Price", "mean"),
            Avg_Inventory=("Inventory", "mean")
        ).sort_values(by="Revenue", ascending=False)
    )

    st.dataframe(store_summary, use_container_width=True)

    st.subheader("📉 Low Inventory Products")
    low_stock_df = filtered_df[filtered_df["Inventory"] < 50][
        ["Date","Store","Region","Category","Product","Inventory","Units_Sold"]
    ]
    if low_stock_df.empty:
        st.success("No low inventory products in current selection.")
    else:
        st.dataframe(low_stock_df, use_container_width=True)

with tab4:
    st.subheader("📝Filtered Dataset")
    st.dataframe(filtered_df, use_container_width=True)

    csv_data = filtered_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="Download Filtered Data a CSV",
        data=csv_data,
        file_name="retail_data.csv",
        mime="text/csv"
    )

st.markdown("---")
st.subheader("📌 Quick Insights")

top_region = filtered_df.groupby("Region")["Revenue"].sum().idxmax()
top_category = filtered_df.groupby("Category")["Revenue"].sum().idxmax()
top_store = filtered_df.groupby("Store")["Revenue"].sum().idxmax()

st.write(f"**Top Region:** {top_region}")
st.write(f"**Top Category:** {top_category}")
st.write(f"**Top Store:** {top_store}")
st.write(f"**Low Stock Warning:** {low_stock_count} product records have inventory below 50.")
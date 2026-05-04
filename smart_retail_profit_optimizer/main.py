import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt


st.set_page_config(page_title="Smart Retai Profit Optimizer", layout="wide")

def generate_sample_data(n=600):
    np.random.seed(42)

    dates = pd.date_range(start="2024-01-01", periods=n, freq="D")
    product_ids = np.random.randint(1000, 1050, n)
    categories = np.random.choice(
        ["Electronics", "Clothing", "Grocery", "Books", "Home Decor"], n
    )
    regions = np.random.choice(["East", "West", "North", "South"], n)

    price_map = {
        "Electronics": (300, 1500),
        "Clothing" : (10, 70),
        "Books": (10, 40),
        "Home Decor": (50, 150),
        "Grocery": (20, 50),
    }

    prices = []
    costs = []
    units_sold = []
    inventory = []
    discounts = []

    for cat in categories:
        low, high = price_map[cat]
        price = np.random.randint(low, high + 1)
        cost = round(price * np.random.uniform(0.45, 0.8), 2)
        sold = np.random.randint(1, 60)
        inv = np.random.randint(0, 150)
        disc = np.random.choice([0, 5, 10, 15, 20, 25, 30])

        prices.append(price)
        costs.append(cost)
        units_sold.append(sold)
        inventory.append(inv)
        discounts.append(disc)

    df = pd.DataFrame({
        "Date": dates,
        "Product_ID": product_ids,
        "Category": categories,
        "Region": regions,
        "Price": prices,
        "Cost": costs,
        "Units_Sold": units_sold,
        "Inventory": inventory,
        "Discount": discounts
    })

    return df

def prepare_data(df):
    df = df.copy()

    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    df = df.dropna(subset=["Date"])

    required_defaults = {
        "Product_ID": 1000,
        "Category": "Unknown",
        "Region": "Unknown",
        "Price": 0,
        "Cost": 0,
        "Units_Sold": 0,
        "Inventory": 0,
        "Discount": 0
    }

    for col, default in required_defaults.items():
        if col not in df.columns:
            df[col] = default

    numeric_cols = ["Price", "Cost", "Units_Sold", "Inventory", "Discount"]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

    df["Discount_Price"] = df["Price"] * (1- df["Discount"] /100)
    df["Revenue"] = df["Discount_Price"] * df["Units_Sold"]
    df["Total_Cost"] = df["Cost"] * df["Units_Sold"]
    df["Profit"] = df["Revenue"] - df["Total_Cost"]

    df["Profit_Margin_%"] = np.where(
        df["Revenue"] > 0,
        (df["Profit"] / df["Revenue"]) * 100,
        0
    )

    df["Stock_Status"] = np.where(
        df["Inventory"] < 10, "Low Stock",
        np.where(df["Inventory"] > 100, "Overstock", "Normal")
    )

    df["Discounted_Price"] = df["Price"] * (1- df["Discount"] / 100)
    df["Potential_Lost_Sales"] = np.where(
        df["Inventory"] < 10,
        (10 - df["Inventory"]) * df["Discounted_Price"],
        0
    )

    df["Month"] = df["Date"].dt.to_period("M").astype(str)

    return df

def kpi_card(label, value):
    st.metric(label, value)

def safe_bar_chart(series, title, xlabel="", ylabel=""):
    fig, ax = plt.subplots(figsize=(8, 4))
    series.plot(kind="bar", ax=ax)
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    plt.xticks(rotation=45)
    st.pyplot(fig)


def safe_line_chart(df, x_col, y_col, title, xlabel="", ylabel=""):
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.plot(df[x_col], df[y_col], marker="o")
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    plt.xticks(rotation=45)
    st.pyplot(fig)


st.title("Smart Retail Optimizer")
st.write("A business analytics dashboard for pricing, profitability, and inventory decision support.")

st.sidebar.header("Controls")

uploaded_file = st.sidebar.file_uploader("Upload CSV file", type=["csv"])

if uploaded_file is not None:
    raw_df = pd.read_csv(uploaded_file)
    st.sidebar.success("CSV uploaded successully.")
else:
    raw_df = generate_sample_data()
    st.sidebar.info("Using auto-generated sample data.")

df = prepare_data(raw_df)

category_options = sorted(df["Category"].dropna().unique().tolist())
region_options = sorted(df["Region"].dropna().unique().tolist())

selected_categories = st.sidebar.multiselect(
    "Select Category",
    category_options,
    default=category_options
)

selected_regions = st.sidebar.multiselect(
    "Select Region",
    region_options,
    default=region_options
)

min_date = df["Date"].min().date()
max_date = df["Date"].max().date()

date_range = st.sidebar.date_input(
    "Select Date Range",
    [min_date, max_date]
)

if len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date, end_date = min_date, max_date

filtered_df = df[
    (df["Category"].isin(selected_categories)) &
    (df["Region"].isin(selected_regions)) &
    (df["Date"].dt.date >= start_date) &
    (df["Date"].dt.date <= end_date)
].copy()

if filtered_df.empty:
    st.warning("No data available for the selected filters.")
    st.stop()

st.subheader("Executive KPI Summary")

total_revenue = filtered_df["Revenue"].sum()
total_cost = filtered_df["Total_Cost"].sum()
total_profit = filtered_df["Profit"].sum()
avg_margin = filtered_df["Profit_Margin_%"].mean()
total_units = filtered_df["Units_Sold"].sum()
lost_sales = filtered_df["Potential_Lost_Sales"].sum()

c1, c2, c3, c4, c5, c6 = st.columns(6)
with c1:
    kpi_card("Revenue", f"${total_revenue:,.0f}")
with c2:
    kpi_card("Cost", f"${total_cost:,.0f}")
with c3:
    kpi_card("Profit", f"${total_profit:,.0f}")
with c4:
    kpi_card("Avg Margin %", f"{avg_margin:.2f}%")
with c5:
    kpi_card("Units Sold", f"{total_units:,.0f}")
with c6:
    kpi_card("Potential Lost Sales", f"${lost_sales:,.0f}")

st.subheader("Business Alerts")

low_margin_count = (filtered_df["Profit_Margin_%"] < 10).sum()
overstock_count = (filtered_df["Stock_Status"] == "Overstock").sum()
low_stock_count = (filtered_df["Stock_Status"] == "Low Stock").sum()
negative_profit_count = (filtered_df["Profit"] < 0).sum()

a1, a2, a3, a4 = st.columns(4)
a1.error(f"Low Margin Records: {low_margin_count}")
a2.warning(f"Overstock Recors: {overstock_count}")
a3.info(f"Low Stock Records: {low_stock_count}")
a4.error(f"Negative Profit Records: {negative_profit_count}")

st.subheader("Monthly Performance Trends")

monthly = filtered_df.groupby("Month", as_index=False)[["Revenue", "Profit", "Units_Sold"]].sum()

col_t1, col_t2 = st.columns(2)
with col_t1:
    safe_line_chart(monthly, "Month","Revenue","Monthly Revenue Trend", "Month", "Revenue")
with col_t2:
    safe_line_chart(monthly, "Month", "Profit", "Monhtly Profit Trend", "Month", "Profit")

st.subheader("Category and Region Performance")

cat_profit = filtered_df.groupby("Category")["Profit"].sum().sort_values(ascending=False)
region_profit = filtered_df.groupby("Region")["Profit"].sum().sort_values(ascending=False)

col_cp, col_rp = st.columns(2)

with col_cp:
    safe_bar_chart(cat_profit, "Profit by Category", "Category", "Profit")
with col_rp:
    safe_bar_chart(region_profit, "Profit by Region", "Region", "Profit")

st.subheader("Product Performance")

product_summary = filtered_df.groupby("Product_ID", as_index=False).agg({
    "Revenue": "sum",
    "Profit": "sum",
    "Units_Sold": "sum",
    "Inventory": "mean",
    "Profit_Margin_%": "mean"
})


top_products = product_summary.sort_values("Profit", ascending=False).head(10)
bottom_products = product_summary.sort_values("Profit", ascending=True).head(10)

p1, p2 = st.columns(2)

with p1:
    st.write("### Top 10 Products by Profit")
    st.dataframe(top_products, use_container_width=True)

with p2:
    st.write("### Bottom 10 Products by Profit")
    st.dataframe(bottom_products, use_container_width=True)


st.subheader("Inventpry Risk & Restock Insights")
stock_counts = filtered_df["Stock_Status"].value_counts()

col_i1, col_i2 = st.columns(2)
with col_i1:
    safe_bar_chart(stock_counts, "Stock Status Distribution", "Status", "Count")

with col_i2:
    restock_df = filtered_df.groupby("Product_ID", as_index=False).agg({
        "Units_Sold" : "mean",
        "Inventory": "mean",
        "Discounted_Price": "mean"
    })
    
    restock_df["Suggested_Restock"] = np.where(
        restock_df["Inventory"] < restock_df["Units_Sold"] * 0.5,
        (restock_df["Units_Sold"] * 1.5 - restock_df["Inventory"]).clip(lower=0).round(),
        0
    )

    st.write("### Restock Suggestions")
    st.dataframe(
        restock_df[restock_df["Suggested_Restock"] > 0].sort_values(
            "Suggested_Restock", ascending=False
        ),
        use_container_width=True
    )


st.subheader("What-If Pricing Simulator")
product_list = sorted(filtered_df["Product_ID"].unique().tolist())
selected_product = st.selectbox("Choose Product for Simulation", product_list)

sim_df = filtered_df[filtered_df["Product_ID"] == selected_product]

if not sim_df.empty:
    avg_price = sim_df["Price"].mean()
    avg_cost = sim_df["Cost"].mean()
    avg_units = sim_df["Units_Sold"].mean()
    
    st.write("### Current Product Metrics")
    s1, s2, s3 = st.columns(3)
    s1.metric("Average Price", f"${avg_price:.2f}")
    s2.metric("Average Cost", f"${avg_cost:.2f}")
    s3.metric("Average Units Sold", f"{avg_units:.1f}")

    price_change_pct = st.slider("Adjust Price by %", -30, 30, 0, 1)

    new_price = avg_price * (1 + price_change_pct / 100)

    estimated_units = avg_units * (1- (price_change_pct * 0.015))
    estimated_units = max(0, estimated_units)

    simulated_revenue = new_price * estimated_units
    simulated_cost  = avg_cost * estimated_units
    simulated_profit = simulated_revenue - simulated_cost
    simulated_margin = (simulated_profit / simulated_revenue * 100) if simulated_revenue > 0 else 0

    st.write("### Simulated Outcome")
    r1, r2, r3, r4 = st.columns(4)
    r1.metric("New Price", f"${new_price:.2f}")
    r2.metric("Estimated Units", f"${estimated_units:.1f}")
    r3.metric("Estimated Revenue", f"${simulated_revenue:.2f}")
    r4.metric("Estimated Profit", f"${simulated_profit:.2f}")


    st.write(f"Estimated Margin: **{simulated_margin:.2f}%**")

    comparison_df  = pd.DataFrame({
        "Scenario" : ["Current", "Simulated"],
        "Revenue": [avg_price * avg_units, simulated_revenue],
        "Profit": [(avg_price * avg_units) - (avg_cost * avg_units), simulated_profit]
    })

    fig, ax = plt.subplots(figsize=(8, 4))
    x = np.arange(len(comparison_df))
    width = 0.35

    ax.bar(x - width / 2, comparison_df["Revenue"], width, label="Revenue")
    ax.bar(x + width / 2, comparison_df["Profit"], width, label="Profit")
    ax.set_xticks(x)
    ax.set_xticklabels(comparison_df["Scenario"])
    ax.set_title("Current vs Simulated Pricing")
    ax.set_ylabel("Amount")
    ax.legend()
    st.pyplot(fig)


st.subheader("Discount Impact Analysis")

discount_summary = filtered_df.groupby("Discount", as_index=False).agg({
    "Revenue": "sum",
    "Profit": "sum",
    "Units_Sold": "sum"
}).sort_values("Discount")

d1, d2 = st.columns(2)

with d1:
    safe_line_chart(discount_summary, "Discount", "Revenue", "Revenue by Discount Level", "Discount %", "Revenue")
with d2:
    safe_line_chart(discount_summary, "Discount", "Profit", "Profit by Discount Level", "Discount %", "Profit")


st.subheader("Filtered Data Table")
st.dataframe(filtered_df, use_container_width=True)

csv_download = filtered_df.to_csv(index=False).encode("utf-8")
st.download_button(
    label="Download Filtered Data as CSV",
    data=csv_download,
    file_name="proft_data.csv",
    mime="text/csv"
)

st.subheader("Business Recommendation")

recommendations = []

if avg_margin < 15:
    recommendations.append("Average profit margin is low. Review pricing strategy and reduce unnecessary discounts.")

if low_stock_count > 0:
    recommendations.append("Some products are running low on stock. Consider restocking high-demand items to avoid missed sales.")

if overstock_count > 0:
    recommendations.append("Overstock exists in the inventory. Consider promotions or bundle offers for slow-moving items.")

if negative_profit_count > 0:
    recommendations.append("Some records show negative profit. Review costs structure, discounts, and underperforming products.")

if lost_sales > 0:
    recommendations.append("Potential lost sales were detected from low inventory levels. Improve reorder planning and forecasting.")

if len(recommendations) == 0:
    recommendations.append("Performance looks stable. Continue monitoring pricing, margin, and stock balance.")

for i, rec in enumerate(recommendations, start=1):
    st.write(f"{i}. {rec}")
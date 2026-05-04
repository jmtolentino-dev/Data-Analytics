import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.linear_model import LogisticRegression
from io import StringIO

st.set_page_config(page_title="Smart Retail Customer Strategy Simulator", layout="wide")

def generate_sample_data(n=1500, seed=42):
    np.random.seed(seed)

    customer_ids = [f"C{str(i).zfill(4)}" for i in range(1, 301)]
    categories = ["Grocery","Electronics","Clothing","Books","Home Decor"]
    category_price = {
        "Grocery": (20,50),
        "Electronics": (300, 1500),
        "Clothing": (10, 70),
        "Books": (10, 40),
        "Home Decor": (50, 150)
    }

    rows = []
    dates = pd.date_range("2024-01-01", "2024-12-31", freq="D")
    
    for _ in range(n):
        cust = np.random.choice(customer_ids)
        category = np.random.choice(categories, p=[0.40,0.15,0.20,0.10,0.15])
        price = round(np.random.uniform(*category_price[category]), 2)
        units = np.random.randint(1, 8)
        discount = round(np.random.choice([0, 0.05,0.10,0.15,0.20]), 2)
        date = np.random.choice(dates)

        rows.append([
            cust,
            pd.Timestamp(date).strftime("%Y-%m-%d"),
            category,
            units,
            price,
            discount
        ])

    df = pd.DataFrame(rows, columns=[
        "Customer_ID","Date","Product_Category","Units_Sold","Price","Discount"
    ])
    return df

def safe_qcut(series, labels):
    series = pd.to_numeric(series, errors="coerce")
    series = series.fillna(series.median() if not series.dropna().empty else 0)

    try:
        return pd.qcut(series.rank(method="first"), q=4, labels=labels, duplicates="drop")
    except:
        return pd.Series([labels[0]] * len(series), index=series.index)

def score_rfmd(df):
    reference_date = df["Date"].max()

    rfmd = df.groupby("Customer_ID").agg(
        Recency=("Date", lambda x: (reference_date - x.max()).days),
        Frequency=("Customer_ID", "count"),
        Monetary=("Revenue", "sum"),
        Diversity=("Product_Category", "nunique")
    ).reset_index()
    

    rfmd["R_Score"] = safe_qcut(rfmd["Recency"],[4,3,2,1])
    rfmd["F_Score"] = safe_qcut(rfmd["Frequency"],[1,2,3,4])
    rfmd["M_Score"] = safe_qcut(rfmd["Monetary"],[1,2,3,4])
    rfmd["D_Score"] = safe_qcut(rfmd["Diversity"],[1,2,3,4])

    rfmd["RFMD_Total"] = (
        rfmd["R_Score"].astype(int) +
        rfmd["F_Score"].astype(int) +
        rfmd["M_Score"].astype(int) +
        rfmd["D_Score"].astype(int)
    )

    rfmd["Segment"] = pd.cut(
        rfmd["RFMD_Total"],
        bins=[0, 6, 10, 14, 16],
        labels=["Likely to Churn", "Low Value", "Medium Value", "High Value"],
        include_lowest=True
    )

    return rfmd

def churn_model(rfmd):
    rfmd = rfmd.copy()

    rfmd["Churn_Label"] = np.where(
        (rfmd["Recency"] > rfmd["Recency"].median()) & (rfmd["Frequency"] < rfmd["Frequency"].median()),
        1, 0
    )

    X = rfmd[["Recency", "Frequency", "Monetary", "Diversity"]]
    y = rfmd["Churn_Label"]

    model = LogisticRegression(max_iter=1000)
    model.fit(X, y)
    rfmd["Churn_Probability"] = model.predict_proba(X)[:, 1]

    def classify_risk(x):
        if x >= 0.70:
            return "High Risk"
        elif x >= 0.40:
            return "Median Risk"
        return "Low Risk"
    
    rfmd["Churn_Risk"] = rfmd["Churn_Probability"].apply(classify_risk)
    return rfmd

st.title("Smart Retail Customer Strategy Simulator")
st.caption("Retail Analytics Project witg RFMD, Churn Scoring, and Business Strategy Simulation")

st.sidebar.header("Controls")

data_option = st.sidebar.radio("Choose Date Source", ["Use Sample Data", "Upload CSV"])

uploaded_file = None
if data_option == "Upload CSV":
    uploaded_file = st.sidebar.file_uploader("Upload your retail CSV", type=["csv"])

st.sidebar.markdown("### Simulation Settings")
discount_change = st.sidebar.slider("Increase Discount (%)", 0, 30, 10)
retention_effect = st.sidebar.slider("Retentio Campaign Improvement (%)", 0, 40, 15)

if data_option == "Upload CSV" and uploaded_file is not None:
    df = pd.read_csv(uploaded_file)
else:
    df = generate_sample_data()

required_cols = ["Customer_ID", "Date", "Product_Category", "Units_Sold", "Price", "Discount"]

missing_cols = [col for col in required_cols if col not in df.columns]
if missing_cols:
    st.error(f"Missing Required columns: {missing_cols}")
    st.stop()

df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
df = df.dropna(subset=["Date"]).copy()

df["Units_Sold"] = pd.to_numeric(df["Units_Sold"], errors="coerce")
df["Price"] = pd.to_numeric(df["Price"], errors="coerce")
df["Discount"] = pd.to_numeric(df["Discount"], errors="coerce")

df= df.dropna(subset=["Units_Sold", "Price", "Discount"]).copy()
df["Revenue"] = df["Units_Sold"] * df["Price"] * (1- df["Discount"])

total_revenue = df["Revenue"].sum()
total_customers = df["Customer_ID"].nunique()
total_transactions = len(df)
avg_order_value = df["Revenue"].mean()

col1,col2,col3,col4 = st.columns(4)
col1.metric("Total Revenue", f"${total_revenue:,.2f}")
col2.metric("Customers", f"{total_customers:,}")
col3.metric("Transaction", f"{total_transactions:,}")
col4.metric("Avg Transaction Value", f"${avg_order_value:,.2f}")

with st.expander("View Raw Data"):
    st.dataframe(df.head(20), use_container_width=True)

rfmd = score_rfmd(df)
rfmd = churn_model(rfmd)

sim_df = df.copy()
sim_df["Sim_Discount"] = (sim_df["Discount"] + discount_change / 100).clip(upper=0.80)
sim_df["Sim_Revenue"] = sim_df["Units_Sold"] * sim_df["Price"] * (1-sim_df["Sim_Discount"])

base_revenue = df["Revenue"].sum()
sim_revenue = sim_df["Sim_Revenue"].sum()

base_avg_churn = rfmd["Churn_Probability"].mean()
sim_avg_churn = base_avg_churn * (1 - retention_effect / 100 )

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Overview", "Customer Segments", "Churn Analysis", "Strategy Simulator", "Download Results"
])

with tab1:
    st.subheader("Business Overview")

    col1, col2 = st.columns(2)
    
    with col1:
        revenue_by_categiry = df.groupby("Product_Category")["Revenue"].sum().sort_values(ascending=False)
        fig,ax= plt.subplots(figsize=(8,5))
        revenue_by_categiry.plot(kind="bar", ax=ax)
        ax.set_title("Revenue by Product Category")
        ax.set_ylabel("Revenue")
        st.pyplot(fig)

    with col2:
        monthly_revenue = df.groupby(df["Date"].dt.to_period("M"))["Revenue"].sum()
        monthly_revenue.index = monthly_revenue.index.astype(str)
        fig, ax = plt.subplots(figsize=(8,5))
        monthly_revenue.plot(kind="line", marker="o", ax=ax)
        ax.set_title("Monthly Revenue Trend")
        ax.set_ylabel("Revenue")
        ax.tick_params(axis="x", rotation=45)
        st.pyplot(fig)

with tab2:
    st.subheader("RFMD Customer Segmentation")
    col1, col2 = st.columns(2)

    with col1:
        seg_counts = rfmd["Segment"].value_counts().sort_index()
        fig, ax = plt.subplots(figsize=(8,5))
        seg_counts.plot(kind="bar", ax=ax)
        ax.set_title("Customer Segment Distribution")
        ax.set_ylabel("Number of Customers")
        st.pyplot(fig)
    
    with col2:
        avg_rfmd = rfmd.groupby("Segment")[["Recency", "Frequency","Monetary","Diversity"]].mean()
        fig, ax = plt.subplots(figsize=(8,5))
        avg_rfmd.plot(kind="bar", ax=ax)
        ax.set_title("Average RFMD Values by Segment")
        ax.set_ylabel("Average Value")
        ax.tick_params(axis="x", rotation=20)
        st.pyplot(fig)


    st.markdown("### Top High-Value Customers")
    top_customers = rfmd.sort_values("Monetary", ascending=False).head(10)
    st.dataframe(top_customers[[
        "Customer_ID","Recency","Frequency","Monetary","Diversity","Segment"
    ]], use_container_width=True)


with tab3:
    st.subheader("Churn Ris Analysis")

    col1, col2 = st.columns(2)

    with col1:
        risk_counts = rfmd["Churn_Risk"].value_counts()
        fig,ax = plt.subplots(figsize=(8,5))
        risk_counts.plot(kind="bar", ax=ax)
        ax.set_title("Churn Risk Distribution")
        ax.set_ylabel("Customers")
        st.pyplot(fig)

    with col2:
        fig, ax = plt.subplots(figsize=(8,5))
        ax.hist(rfmd["Churn_Probability"], bins=20)
        ax.set_title("Churn Probability Distribution")
        ax.set_xlabel("Probability")
        ax.set_ylabel("Frequency")
        st.pyplot(fig)

    st.markdown("### Customers at Highest Risk")
    high_risk = rfmd.sort_values("Churn_Probability",ascending=False).head(15)
    st.dataframe(high_risk[[
        "Customer_ID","Recency","Frequency","Monetary",
        "Diversity", "Churn_Probability","Churn_Risk","Segment"
    ]], use_container_width=True)

with tab4:
    st.subheader("Strategy Simulator")

    col1, col2, col3 = st.columns(3)
    col1.metric("Base Revenue", f"${base_revenue:,.2f}")
    col2.metric("Simulated Revenue", f"${sim_revenue:,.2f}", delta=f"{sim_revenue - base_revenue:,.2f}")
    col3.metric("Projected Avg Churn", f"${sim_avg_churn:.2%}", delta=f"{sim_avg_churn - base_avg_churn:.2%}")

    compare_df = pd.DataFrame({
        "Scenario": ["Current", "Simulated"],
        "Revenue": [base_revenue, sim_revenue],
        "Average Churn": [base_avg_churn, sim_avg_churn],
    })

    col1, col2  = st.columns(2)

    with col1:
        fig,ax = plt.subplots(figsize=(7,5))
        ax.bar(compare_df["Scenario"], compare_df["Revenue"])
        ax.set_title("Revenue Comparison")
        ax.set_ylabel("Revenue")
        st.pyplot(fig)

    with col2:
        fig,ax = plt.subplots(figsize=(7,5))
        ax.bar(compare_df["Scenario"], compare_df["Average Churn"])
        ax.set_title("Average Churn Comparison")
        ax.set_ylabel("Churn Rate")
        st.pyplot(fig)

    st.markdown("### Strategy Interpretation")

    revenue_change = sim_revenue - base_revenue
    if revenue_change > 0:
        st.success("The simulated strategy improves revenue based on the current assumptions.")
    elif revenue_change < 0:
        st.warning("The simulated discount strategy reduces revenue. Consider lowering the discount increase.")
    else:
        st.info("The strategy prodcues no major revenue change.")

    if sim_avg_churn < base_avg_churn:
        st.success("Retention Settings help reduce projected churn risk.")
    else:
        st.warning("Retention settings are nor improving churn in this scenario.")

with tab5:
    st.subheader("Download Customer Segmentation Results")

    export_df = rfmd.copy()
    csv_data = export_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Download RFMD and Churn results as CSV",
        data=csv_data,
        file_name="results.csv",
        mime="text/csv"
    )

    st.dataframe(export_df.head(20), use_container_width=True)
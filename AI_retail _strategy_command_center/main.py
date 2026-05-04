import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score, accuracy_score
from sklearn.preprocessing import LabelEncoder


st.set_page_config(page_title="AI Retail Strategy Command Center", layout="wide")

def generate_sample_data(n=1200, seed=42):
    np.random.seed(seed)

    categories = ["Electronics", "Clothing", "Grocery", "Books", "Home Decor"]
    regions = ["North", "South", "East", "West"]
    weather = ["Sunny", "Rainy", "Cloudy"]
    holiday = ["Yes", "No"]
    stores = [f"S{i}" for i in range(1, 11)]
    products = [f"P{i}" for i in range(1, 31)]

    rows = []
    base_date = pd.Timestamp("2025-01-01")

    for i in range(n):
        category = np.random.choice(categories)
        region = np.random.choice(regions)
        weather_condition = np.random.choice(weather)
        holiday_flag  = np.random.choice(holiday, p=[0.2, 0.8])
        store = np.random.choice(stores)
        product = np.random.choice(products)

        if category == "Category" == "Electronics":
            price = np.random.uniform(300, 1500)
        elif category == "Clothing":
            price = np.random.uniform(10, 70)
        elif category == "Books":
            price = np.random.uniform(10, 40)
        elif category == "Home Decor":
            price = np.random.uniform(50, 150)
        else: 
            price = np.random.uniform(20, 50)
        
        discount = np.random.choice([0, 5, 10, 15, 20, 25, 30])
        inventory = np.random.randint(50, 500)
        competitor_price = price * np.random.uniform(0.9, 1.1)
        day = base_date + pd.Timedelta(days=np.random.randint(0, 180))

        demand_base = 50

        if category == "Grocery":
            demand_base += 40
        if category == "Electronics":
            demand_base -= 15
        if holiday_flag == "Yes":
            demand_base += 20
        if weather_condition == "Rainy" and category in ["Books", "Home Decor"]:
            demand_base += 8

        discount_effect = discount * 1.5
        price_effect = -price / 50
        competitor_effect = (competitor_price - price) / 10
        region_effect = {"North": 3, "South": 7, "East": 5, "West": 4}[region]

        units_sold = max(
            1,
            int(
                demand_base
                + discount_effect
                + price_effect
                + competitor_effect
                + region_effect
                + np.random.normal(0, 8)
            ),
        )

        units_ordered = units_sold + np.random.randint(-10, 40)
        forecast = max(1,  int(units_sold + np.random.normal(0, 10)))
        cost = price * np.random.uniform(0.45, 0.7)
        revenue = units_sold * price * (1 - discount / 100)
        profit = units_sold * ((price * (1 - discount / 100)) - cost)
        stockout_risk = 1 if units_sold > inventory * 0.8 else 0

        rows.append(
            [
                day,
                store,
                product,
                category,
                region,
                inventory,
                units_sold,
                units_ordered,
                forecast,
                round(price, 2),
                discount,
                weather_condition,
                holiday_flag,
                round(competitor_price ,2),
                round(cost, 2),
                round(revenue, 2),
                round(profit, 2),
                stockout_risk,
            ]
        )
    
    columns = [
        "Date",
        "Store ID",
        "Product ID",
        "Category",
        "Region",
        "Inventory Level",
        "Units Sold",
        "Units Ordered",
        "Demand Forecast",
        "Price",
        "Discount",
        "Weather Condition",
        "Holiday/Promotion",
        "Competitor Pricing",
        "Unit Cost",
        "Revenue",
        "Profit",
        "Stockout Risk"
    ]
    return pd.DataFrame(rows, columns=columns)


def preprocess_data(df):
    data = df.copy()

    if "Date" in data.columns:
        data["Date"] = pd.to_datetime(data["Date"], errors="coerce")
        data["Month"] = data["Date"].dt.month.fillna(0).astype(int)
        data["DayOfWeek"] = data["Date"].dt.dayofweek.fillna(0).astype(int)
    else:
        data["Month"] = 0
        data["DayOfWeek"] = 0

    encoders = {}
    cat_cols = ["Store ID", "Product ID", "Category", "Region", "Weather Condition", "Holiday/Promotion"]

    for col in cat_cols:
        if col in data.columns:
            le = LabelEncoder()
            data[col] = data[col].astype(str)
            data[col] = le.fit_transform(data[col])
            encoders[col] = le

    return data, encoders

def train_models(data):
    feature_cols = [
        "Store ID",
        "Product ID",
        "Category",
        "Region",
        "Inventory Level",
        "Units Ordered",
        "Demand Forecast",
        "Price",
        "Discount",
        "Weather Condition",
        "Holiday/Promotion",
        "Competitor Pricing",
        "Month",
        "DayOfWeek",
    ]

    feature_cols = [c for c in feature_cols if c in data.columns]

    X = data[feature_cols]
    y_sales = data["Units Sold"]
    y_profit = data["Profit"]
    y_risk = data["Stockout Risk"]

    X_train, X_test, y_sales_train, y_sales_test = train_test_split(
        X, y_sales, test_size=0.2, random_state=42
    )

    _, _, y_profit_train, y_profit_test = train_test_split(
        X, y_profit, test_size=0.2, random_state=42
    )

    _, _, y_risk_train, y_risk_test = train_test_split(
        X, y_risk, test_size=0.2, random_state=42
    )

    sales_model = RandomForestRegressor(n_estimators=120, random_state=42)
    profit_model = RandomForestRegressor(n_estimators=120, random_state=42)
    risk_model = RandomForestClassifier(n_estimators=120, random_state=42)

    sales_model.fit(X_train, y_sales_train)
    profit_model.fit(X_train, y_profit_train)
    risk_model.fit(X_train, y_risk_train)

    sales_pred = sales_model.predict(X_test)
    profit_pred = profit_model.predict(X_test)
    risk_pred = risk_model.predict(X_test)

    metrics = {
        "sales_mae": mean_absolute_error(y_sales_test, sales_pred),
        "sales_r2": r2_score(y_sales_test, sales_pred),
        "profit_mae": mean_absolute_error(y_profit_test, profit_pred),
        "profit_r2": r2_score(y_profit_test, profit_pred),
        "risk_acc": accuracy_score(y_risk_test, risk_pred),
        "features": feature_cols,
    }

    return sales_model, profit_model, risk_model, metrics


def inverse_label(le, value):
    try:
        return le.inverse_transform([value])[0]
    except:
        return value
    
def get_encoded_value(encoder, value):
    try:
        return encoder.transform([value])[0]
    except:
        return 0
    

def scenario_optimizer(base_row, sales_model, profilt_model, feature_cols):
    results = []

    price_options = np.linspace(base_row["Price"] * 0.8, base_row["Price"] * 1.2, 7)
    discount_options = [0, 5, 10, 15,20, 25,30]
    inventory_options = [
        max(20, int(base_row["Inventory Level"] * 0.8)),
        int(base_row["Inventory Level"]),
        int(base_row["Inventory Level"] * 1.2),
    ]

    for p in price_options:
        for d in discount_options:
            for inv in inventory_options:
                row = base_row.copy()
                row["Price"] = p
                row["Discount"] = d
                row["Inventory Level"] = inv

                model_input = pd.DataFrame([row])[feature_cols]
                pred_sales = sales_model.predict(model_input)[0]
                pred_profit = profilt_model.predict(model_input)[0]

                results.append({
                    "Price": round(p, 2),
                    "Discount": d,
                    "Inventory Level": inv,
                    "Predicted Units Sold": round(pred_sales, 2),
                    "Predicted Profit": round(pred_profit, 2)
                })

    results_df=  pd.DataFrame(results).sort_values("Predicted Profit", ascending=False)
    return results_df


st.title("AI Retail Strategy Command Center")
st.caption("Streamlit Project: Simulation, Optimization, Forecasting, and Risk Analysis")

st.sidebar.header("Project Controls")
data_mode = st.sidebar.radio("Choose Data Source", ["Generate Sample Data", "Upload CSV"])

if data_mode == "Generate Sample Data":
    sample_size = st.sidebar.slider("Sample Rows", 500, 3000, 1200, 100)
    df= generate_sample_data(sample_size)
else:
    uploaded_file = st.sidebar.file_uploader("Upload Retail CSV", type=["csv"])
    if uploaded_file is not None:
        df = pd.read_csv(uploaded_file)
    else:
        st.info("Upload a CSV or switch to sample data.")
        st.stop()


st.subheader("Data Preview")
st.dataframe(df.head(10), use_container_width=True)

required_cols = [
    "Store ID","Product ID","Category","Region","Inventory Level","Units Ordered",
    "Demand Forecast","Price","Discount","Weather Condition","Holiday/Promotion",
    "Competitor Pricing", "Units Sold", "Profit", "Stockout Risk"
]

missing_cols = [c for c in required_cols if c not in df.columns]
if missing_cols:
    st.error(f"Missing required columns: {missing_cols}")
    st.stop ()


data, encoders = preprocess_data(df)
sales_model, profit_model, risk_model, metrics = train_models(data)
feature_cols = metrics["features"]

st.subheader("Business Overview")
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Revenue", f"${df['Profit'].sum():,.0f}" if "Revenue" in df.columns else "N/A")
col2.metric("Total Profit", f"{df['Profit'].sum():.0f}")
col3.metric("Avg Units Sold", f"{df['Units Sold'].mean():.1f}")
col4.metric("Stockout Risk Rate", f"{df['Stockout Risk'].mean() * 100:.1f}%")

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📈 Insights Dashboard",
    "🤖 Model Performance",
    "🎛 Scenario Simulator",
    "🏆 Strategy Optimizer",
    "📦 Product Intelligence"
])


with tab1:
    st.subheader("Sales and Profit Insights")

    c1, c2 = st.columns(2)

    with c1:
        sales_by_category = df.groupby("Category")["Units Sold"].sum().sort_values()
        fig, ax = plt.subplots(figsize=(7, 4))
        sales_by_category.plot(kind="barh", ax=ax)
        ax.set_title("Units Sold by Category")
        ax.set_xlabel("Units Sold")
        st.pyplot(fig)

    with c2:
        profit_by_region = df.groupby("Region")["Profit"].sum().sort_values()
        fig, ax = plt.subplots(figsize=(7, 4))
        profit_by_region.plot(kind="bar", ax=ax)
        ax.set_title("Profit by Region")
        ax.set_ylabel("Profit")
        st.pyplot(fig)

    if "Date" in df.columns:
        time_df = df.copy()
        time_df["Date"] = pd.to_datetime(time_df["Date"], errors="coerce")
        daily_sales = time_df.groupby("Date")["Units Sold"].sum().reset_index()

        fig, ax = plt.subplots(figsize=(12, 4))
        ax.plot(daily_sales["Date"], daily_sales["Units Sold"])
        ax.set_title("Daily Units Sold Trend")
        ax.set_xlabel("Date")
        ax.set_ylabel("Units Sold")
        st.pyplot(fig)

with tab2:
    st.subheader("ML Model Performance")

    m1, m2, m3 = st.columns(3)
    m1.metric("Sales Model MAE", f"{metrics['sales_mae']:.2f}")
    m2.metric("Sales Model R²", f"{metrics['sales_r2']:.2f}")
    m3.metric("Risk Model Accuracy", f"{metrics['risk_acc']:.2%}")

    m4, m5 = st.columns(2)
    m4.metric("Profit Model MAE", f"{metrics['profit_mae']:.2f}")
    m5.metric("Profit Model R²", f"{metrics['profit_r2']:.2f}")

    st.write("**Features used by the models:**")
    st.write(", ".join(feature_cols))


with tab3:
    st.subheader("Interactive What-If Scenario Simulator")

    original_row = data.iloc[0].copy()

    colA, colB, colC = st.columns(3)

    category_options = list(encoders["Category"].classes_)
    region_options = list(encoders["Region"].classes_)
    weather_options = list(encoders["Weather Condition"].classes_)
    holiday_options = list(encoders["Holiday/Promotion"].classes_)

    selected_category = colA.selectbox("Category", category_options)
    selected_region = colB.selectbox("Region", region_options)
    selected_weather = colC.selectbox("Weather", weather_options)

    colD, colE, colF = st.columns(3)
    selected_holiday = colD.selectbox("Holiday/Promotion", holiday_options)
    price = colE.slider("Price", 5.0, 1600.0, 120.0, 1.0)
    discount = colF.slider("Discount %", 0, 40, 10)

    colG, colH, colI = st.columns(3)
    inventory = colG.slider("Inventory Level", 20, 1000, 250)
    units_ordered = colH.slider("Units Ordered", 10, 1000, 200)
    competitor_price = colI.slider("Competitor Pricing", 5.0, 1700.0, 130.0, 1.0)

    scenario_row = original_row.copy()
    scenario_row["Category"]  = get_encoded_value(encoders["Category"], selected_category)
    scenario_row["Region"] = get_encoded_value(encoders["Region"], selected_region)
    scenario_row["Weather Condition"] = get_encoded_value(encoders["Weather Condition"], selected_weather)
    scenario_row["Holiday/Promotion"] = get_encoded_value(encoders["Holiday/Promotion"], selected_holiday)
    scenario_row["Price"] = price
    scenario_row["Discount"] = discount
    scenario_row["Inventory Level"] = inventory
    scenario_row["Units Ordered"] = units_ordered
    scenario_row["Competitor Pricing"] = competitor_price
    
    model_input = pd.DataFrame([scenario_row])[feature_cols]

    pred_sales = sales_model.predict(model_input)[0]
    pred_profit = profit_model.predict(model_input)[0]
    pred_risk = risk_model.predict(model_input)[0]
    risk_proba = risk_model.predict_proba(model_input)[0][1] if hasattr(risk_model, "predict_proba") else 0

    s1, s2, s3 = st.columns(3)

    s1.metric("Predicted Units Sold", f"{pred_sales:,.1f}")
    s2.metric("Predicted Profit", f"${pred_profit:,.2f}")
    s3.metric("Stockout Risk Probability", f"{risk_proba:.1%}")

    if pred_risk == 1:
        st.error("High stockout risk detected. Consider increasing inventory or reducing discount pressure.")
    else:
        st.success("Stock level looks manageable for this scenario.")

with tab4:
    st.subheader("Best Strategy Recommendation")

    base_row = scenario_row.copy()
    optimized_df = scenario_optimizer(base_row, sales_model, profit_model, feature_cols)
    best = optimized_df.iloc[0]

    o1, o2, o3, o4 = st.columns(4)
    o1.metric("Best Price", f"{best['Price']:,.2f}")
    o2.metric("Best Discount", f"${int(best['Discount'])}%")
    o3.metric("Best Inventory", f"{int(best['Inventory Level'])}")
    o4.metric("Best Predicted Profit", f"{best['Predicted Profit']:,.2f}")

    st.write("### Top 10 Recommended Strategies")
    st.dataframe(optimized_df.head(10), use_container_width=True)
    
    fig, ax = plt.subplots(figsize=(10,4))
    ax.plot(optimized_df.head(20)["Predicted Profit"].values)
    ax.set_title("Predicted Prodit Across Top Strategies")
    ax.set_xlabel("Strategy Rank")
    ax.set_ylabel("Predicted Profit")
    st.pyplot(fig)

with tab5:
    st.subheader("Product and Store Intelligence")

    c1, c2 = st.columns(2)

    with c1:
        top_products = df.groupby("Product ID")["Profit"].sum().sort_values(ascending=False).head(10)
        fig, ax = plt.subplots(figsize=(8, 4))
        top_products.plot(kind="bar", ax=ax)
        ax.set_title("Top 10 Products by Profit")
        ax.set_ylabel("Profit")
        st.pyplot(fig)
    

    with c2:
        store_perf = df.groupby("Store ID")[["Units Sold","Profit"]].sum().sort_values("Profit",ascending=False)
        fig, ax = plt.subplots(figsize=(8, 4))
        ax.bar(store_perf.index.astype(str), store_perf["Profit"])
        ax.set_title("Store Profit Comparison")
        ax.set_xlabel("Store")
        ax.set_ylabel("Profit")
        st.pyplot(fig)

    st.write("### Store Performance Table")
    st.dataframe(store_perf.reset_index(), use_container_width=True)


st.markdown("---")
st.write("Built with Streamlit, Pandas, Scikit-learn, and Matplotlib")
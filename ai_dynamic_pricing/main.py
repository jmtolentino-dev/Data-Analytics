import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score

st.set_page_config(
    page_title = "AI Dynamic Pricing & Revenue Optimizer",
    layout="wide"
)

st.title("AI Dynamic Pricing & Revenue Optimizer")
st.write("This app predicts demand, recomments optimal prices, and estimates revenue and profit impact.")

@st.cache_data
def create_dataset(n=1500):
    np.random.seed(42)

    categories = ["Electronics", "Clothing", "Home", "Grocery"]

    data  = pd.DataFrame({
        "Product_ID": np.random.randint(1000, 1100, n),
        "Category" : np.random.choice(categories, n),
        "Base_Price" : np.random.uniform(5, 400, n),
        "Cost": np.random.uniform(5, 300, n),
        "Competitor_Price" : np.random.uniform(10, 500, n),
        "Seasonality" : np.random.choice([0, 1], n, p=[0.75, 0.25]),
        "Promotion" : np.random.choice([0, 1], n, p=[0.75, 0.25]),  
        "Customer_Rating" : np.round(np.random.uniform(2.5, 5.0, n), 1)
    })

    data["Cost"] = np.where(
        data["Cost"] >= data["Base_Price"],
        data["Base_Price"] * np.random.uniform(0.4, 0.8, n),
        data["Cost"]
    )

    category_effects = {
        "Electronics": 1.00,
        "Clothing": 1.15,
        "Home": 0.95,
        "Grocery": 1.30
    }

    demand = []

    for _, row in data.iterrows():
        price_effect = max(20, 350 - 0.7 * row["Base_Price"])
        competitor_effect = 0.25 * row["Competitor_Price"]
        promo_effect = 45 if row["Promotion"] == 1 else 0
        seasonal_effect = 30 if row["Seasonality"] == 1 else 0
        rating_effect = row["Customer_Rating"] * 18
        category_multiplier = category_effects[row["Category"]]
        noise = np.random.normal(0, 20)

        d = (price_effect + competitor_effect + promo_effect + seasonal_effect + rating_effect + noise)
        demand.append(max(5, int(d)))

    data["Demand"]  = demand
    data["Revenue"] = data["Base_Price"] * data["Demand"]
    data["Profit"] = (data["Base_Price"] - data["Cost"]) * data["Demand"]

    return data
    
data = create_dataset()

@st.cache_data
def prepare_features(df):
    model_df = pd.get_dummies(df, columns=["Category"], drop_first=True)

    feature_cols = [
        "Base_Price",
        "Cost",
        "Competitor_Price",
        "Seasonality",
        "Promotion",
        "Customer_Rating"
    ] + [col for col in model_df.columns if col.startswith("Category_")]

    X = model_df[feature_cols]
    y = model_df["Demand"]

    return model_df,X, y, feature_cols

model_df, X, y, feature_cols = prepare_features(data)

@st.cache_resource
def train_model(X, y):
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    model = RandomForestRegressor(
        n_estimators=200,
        max_depth=10,
        random_state=42
    )
    model.fit(X_train, y_train)

    predictions = model.predict(X_test)
    
    mae = mean_absolute_error(y_test, predictions)
    r2 = r2_score(y_test, predictions)

    return model, mae, r2

model, mae, r2 = train_model(X, y)

def build_input_row(price, cost, competitor_price, seasonality, promotion, rating, category, feature_cols):
    row = {
        "Base_Price": price,
        "Cost" : cost,
        "Competitor_Price": competitor_price,
        "Seasonality" : seasonality,
        "Promotion": promotion,
        "Customer_Rating": rating
    }

    for col in feature_cols:
        if col.startswith("Category_"):
            row[col] = 0
    
    category_col = f"Category_{category}"
    if category_col in row:
        row[category_col] = 1

    return pd.DataFrame([row], columns=feature_cols)

def predict_demand(price, cost, competitor_price, seasonality, promotion, rating, category):
    input_df = build_input_row(
        price, cost, competitor_price, seasonality, promotion, rating, category, feature_cols
    )
    predicted = model.predict(input_df)[0]
    return max(0, predicted)

def optimize_price_for_product(cost, current_price, competitor_price, seasonality, promotion, rating, category):
    min_price = max(cost * 1.05, 1)
    max_price = max(current_price * 1.8, cost * 1.2)

    price_range = np.linspace(min_price, max_price, 30)

    best_price_revenue = current_price
    best_revenue = -1

    best_price_profit = current_price
    best_profit = -1

    results = []

    for p in price_range:
        demanad_pred = predict_demand(
            p, cost, competitor_price, seasonality, promotion,rating, category
        )
        revenue = p * demanad_pred
        profit = (p - cost) * demanad_pred

        results.append({
            "Test_Price" : round(p, 2),
            "Predicted_Demand" : round(demanad_pred, 2),
            "Predicted_Revenue": round(revenue, 2),
            "Predicted_Profit" : round(profit, 2)
        })

        if revenue > best_revenue:
            best_revenue = revenue
            best_price_revenue = p

        if profit > best_profit:
            best_profit = profit
            best_price_profit = p

    results_df = pd.DataFrame(results)
    return round(best_price_revenue, 2), round(best_revenue, 2), round(best_price_profit, 2), round(best_profit, 2), results_df

def estimate_price_elasticity(price, cost, competitor_price, seasonlity, promotion, rating, category):
    price_low = price * 0.95
    price_high = price * 1.05

    demand_low = predict_demand(price_low, cost, competitor_price, seasonlity, promotion, rating, category)
    demand_high = predict_demand(price_high, cost, competitor_price, seasonlity, promotion, rating, category)

    if price == 0 or demand_low == 0:
        return 0
    
    pct_change_demand = (demand_high - demand_low) / demand_low
    pct_change_price = (price_high - price_low) / price_low

    if pct_change_price == 0:
        return 0
    
    elasticity = pct_change_demand / pct_change_price
    return round(elasticity, 2)

st.sidebar.header("Simulation Inputs")

category = st.sidebar.selectbox("Category", ["Electronics", "Clothing", "Home", "Grocery"])
current_price = st.sidebar.slider("Current Price", 10.0, 500.0, 120.0, 1.0)
cost = st.sidebar.slider("Cost", 5.0, 300.0, 70.0, 1.0)
competitor_price = st.sidebar.slider("Customer Price", 10.0, 500.0, 130.0, 1.0)
customer_rating = st.sidebar.slider("Customer Rating", 1.0, 5.0, 4.2, 0.1)
seasonality = st.sidebar.selectbox("Seasonality", [0,1], format_func=lambda x: "Yes" if x == 1 else "No")
promotion = st.sidebar.selectbox("Promotion", [0,1], format_func=lambda x: "Yes" if x == 1 else "No")

if cost >= current_price:
    st.sidebar.warning("Cost should normally be lower than current price.")

st.subheader("Model Performance")

col1, col2 = st.columns(2)
col1.metric("MAE", f"{mae:.2f}")
col2.metric("R² Score", f"{r2:2f}")

predicted_demand = predict_demand(
    current_price, cost, competitor_price, seasonality, promotion, customer_rating, category
)
current_revenue = current_price * predicted_demand
current_profit = (current_price - cost) * predicted_demand

elasticity = estimate_price_elasticity(
    current_price, cost, competitor_price, seasonality, promotion, customer_rating, category
)

best_price_revenue, best_revenue, best_price_profit, best_profit, simulation_df = optimize_price_for_product(
    cost, current_price, competitor_price, seasonality, promotion, customer_rating, category
)

st.subheader("Current Scenario Results")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Predicted Demand", f"{predicted_demand:.0f}")
c2.metric("Estimated Revenue", f"${current_revenue:.2f}")
c3.metric("Estimated Profit", f"${current_profit:.2f}")
c4.metric("Price Elasticity", f"{elasticity}")

st.subheader("Optimization Results")

o1, o2 = st.columns(2)

with o1:
    st.markdown("### Revenue Optimization")
    st.metric("Best Price for Revenue", f"${best_price_revenue:,.2f}")
    st.metric("Max Predicted Revenue", f"${best_revenue:,.2f}")

with o2:
    st.markdown("### Profit Optimization")
    st.metric("Best Price for Profit", f"${best_price_profit:,.2f}")
    st.metric("Max Predicted Profit", f"${best_profit:,.2f}")


st.subheader("Price Simulation Chart")

fig1, ax1 = plt.subplots(figsize=(10, 5))
ax1.plot(simulation_df["Test_Price"], simulation_df["Predicted_Revenue"], marker="o")
ax1.set_xlabel("Test Price")
ax1.set_ylabel("Predicted Revenue")
ax1.set_title("Price vs Predicted Revenue")
st.pyplot(fig1)

fig2, ax2 = plt.subplots(figsize=(10, 5))
ax2.plot(simulation_df["Test_Price"], simulation_df["Predicted_Profit"], marker="o")
ax2.set_xlabel("Test Price")
ax2.set_ylabel("Predicted Profit")
ax2.set_title("Price vs Predicted Profit")
st.pyplot(fig2)

fig3,ax3 = plt.subplots(figsize=(10,5))
ax3.plot(simulation_df["Test_Price"])
ax3.set_xlabel("Test Price")
ax3.set_ylabel("Predicted Demand")
ax3.set_title("Price vs Predicted Demand")
st.pyplot(fig3)

st.subheader("Feature Importance")

importance_df = pd.DataFrame({
    "Feature" : feature_cols,
    "Importance": model.feature_importances_
}).sort_values(by="Importance", ascending=False)

st.dataframe(importance_df, use_container_width=True)

fig4, ax4 = plt.subplots(figsize=(10, 5))
ax4.bar(importance_df["Feature"], importance_df["Importance"])
ax4.set_title("Model Feature Importance")
ax4.set_xlabel("Feature")
ax4.set_ylabel("Importance")
plt.xticks(rotation=45, ha="right")
st.pyplot(fig4)

st.subheader("Sample Dataset Preview")
st.dataframe(data.head(20), use_container_width=True)

csv = data.to_csv(index=False).encode("utf-8")
st.download_button(
    label="Download Sample Dataset CSV",
    data=csv,
    file_name = "pricing_data.csv",
    mime="text/csv"
)

st.subheader("Business Insight")

if best_price_revenue > current_price:
    st.success(
        f"Raising the price from ${current_price:.2f} to about ${best_price_revenue:.2f} may improve revenue."
    )
elif best_price_revenue < current_price:
    st.info(
        f"Lowering the price from ${current_price:.2f} to about ${best_price_revenue:.2f} may improve revenue."
    )
else:
    st.info ("The current price is already close to the best revenue price.")

if best_price_profit > current_price:
    st.success(
        f"For profit, a higher price near ${best_price_profit:.2f} may perform better."
    )
elif best_price_profit < current_price:
    st.info(
        f"For profit, a lower price near ${best_price_profit:.2f} may perform better."
    )
else:
    st.info("The current price is already close to the best profit price.")



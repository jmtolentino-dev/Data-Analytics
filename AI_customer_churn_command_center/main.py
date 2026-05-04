import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, confusion_matrix, classification_report

st.set_page_config(page_title="AI Customer Churn Command Center", layout="wide")

@st.cache_data
def generate_data(n=1000):
    np.random.seed(42)

    categories = ["Electronics", "Clothing", "Grocery", "Books", "Home Decor"]

    df = pd.DataFrame({
        "Customer_ID" : range(1, n + 1),
        "Age" : np.random.randint(18, 70, n),
        "Gender": np.random.choice(["Male", "Female"], n, p=[0.48, 0.52]),
        "Tenure_Months": np.random.randint(1, 72, n),
        "Total_Spend": np.random.randint(100, 8000, n),
        "Purchase_Frequency": np.random.randint(1, 25, n),
        "Last_Purchase_Days": np.random.randint(1, 150, n),
        "Discount_Usage_Pct": np.random.randint(0, 100, n),
        "Satisfaction_Score": np.random.randint(1, 11, n),
        "Support_Tickets": np.random.randint(0, 8, n),
        "Product_Category": np.random.choice(categories, n, p=[0.22, 0.20, 0.28, 0.12, 0.18]),
        "City_Tier": np.random.choice(["Urban", "Suburban", "Rural"], n, p=[0.45, 0.35, 0.20]),
        "Engagement_Score": np.random.randint(20, 100, n),
        "Returns_Count": np.random.randint(0, 6, n)
    })

    churn_score= (
        (df["Last_Purchase_Days"] / 150) * 0.30 +
        ((10 - df["Satisfaction_Score"]) / 10) * 0.20 + 
        ((25 - df["Purchase_Frequency"]) / 25) * 0.18 +
        (df["Support_Tickets"] / 8) * 0.10 + 
        (df["Returns_Count"] /6) * 0.08 + 
        ((100 - df["Engagement_Score"]) / 100) * 0.14
    )

    noise = np.random.normal(0, 0.05, n)
    churn_probability = np.clip(churn_score + noise, 0, 1)
    df["Churn"] = (churn_probability > 0.52).astype(int)

    return df

df = generate_data()


df_model = df.copy()

gender_map = {"Male": 0, "Female": 1}
city_map = {"Urban": 0, "Suburban": 1, "Rural": 2}
category_map = {cat:i for i, cat in enumerate(df_model["Product_Category"].unique())}

df_model["Gender"] = df_model["Gender"].map(gender_map)
df_model["City_Tier"] = df_model["City_Tier"].map(city_map)
df_model["Product_Category"] = df_model["Product_Category"].map(category_map)

feature_cols = [
    "Age", "Gender", "Tenure_Months", "Total_Spend", "Purchase_Frequency",
    "Last_Purchase_Days", "Discount_Usage_Pct", "Satisfaction_Score",
    "Support_Tickets", "Product_Category", "City_Tier",
    "Engagement_Score", "Returns_Count"
]

X = df_model[feature_cols]
y = df_model["Churn"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2,random_state=42, stratify=y
)

model = RandomForestClassifier(
    n_estimators=200,
    max_depth=8,
    min_samples_split=8,
    random_state=42
)
model.fit(X_train, y_train)

y_pred = model.predict(X_test)
y_prob = model.predict_proba(X_test)[:, 1]

df["Churn_Probability"] = model.predict_proba(X)[:, 1]

def risk_level(p):
    if p >= 0.70:
        return "High Risk"
    elif p >= 0.40:
        return "Medium Risk"
    return "Low Risk"

df["Risk_Level"] = df["Churn_Probability"].apply(risk_level)

def recommend_action(row):
    if row["Risk_Level"] == "High Risk":
        if row["Satisfaction_Score"] <= 4:
            return "Urgent service recovery + customer call"
        elif row["Last_Purchase_Days"] >= 90:
            return "Win-back campaign with strong offer"
        else:
            return "Personalized retention discount"
    elif row["Risk_Level"] == "Medium Risk":
        if row["Purchase_Frequency"] < 8:
            return "Targeted engagement email sequence"
        else:
            return "Bundle recommendation / loyalty points"
    else:
        if row["Total_Spend"] > df["Total_Spend"].median():
            return "Upsell premium products"
        return "Maintain with loyalty nurturing"
    
df["Recommended_Action"] = df.apply(recommend_action, axis=1)

st.sidebar.title("Dashboard Filters")

selected_risk = st.sidebar.multiselect(
    "Risk_Level",
    options=sorted(df["Risk_Level"].unique()),
    default=sorted(df["Risk_Level"].unique())
)

selected_category = st.sidebar.multiselect(
    "Product Category",
    options=sorted(df["Product_Category"].unique()),
    default=sorted(df["Product_Category"].unique())
)

selected_city = st.sidebar.multiselect(
    "City Tier",
    options=sorted(df["City_Tier"].unique()),
    default=sorted(df["City_Tier"].unique())
)

filtered_df = df[
    (df["Risk_Level"].isin(selected_risk)) &
    (df["Product_Category"].isin(selected_category)) & 
    (df["City_Tier"].isin(selected_city))
].copy()

st.title("🤖 AI Customer Churn Command Center")
st.markdown("A Analytics Dashboard for predicting churn, explaining risk, and recommending retention actions.")

col1, col2, col3, col4, col5 = st.columns(5)

col1.metric("Customers", f"{len(filtered_df):,}")
col2.metric("Churn Rate", f"{filtered_df['Churn'].mean()*100:.1f}%")
col3.metric("Avg Churn Risk", f"{filtered_df['Churn_Probability'].mean()*100:.1f}%")
col4.metric("High Risk Customers", f"{(filtered_df['Risk_Level'] == 'High Risk').sum():,}")
col5.metric("Avg Spend", f"{filtered_df['Total_Spend'].mean():,.0f}")


st.subheader("Model Performance")

acc = accuracy_score(y_test, y_pred)
cm = confusion_matrix(y_test, y_pred)

a1, a2 = st.columns(2)

with a1:
    st.write(f"**Accuracy:** {acc:.3f}")
    st.write("**Confusion Matrix:**")
    cm_df = pd.DataFrame(
        cm,
        index=["Actual No Churn", "Actual Churn"],
        columns=["Predicted No Churn", "Predicted Churn"]
    )
    st.dataframe(cm_df, use_container_width=True)

with a2:
    report = classification_report(y_test, y_pred, output_dict=True)
    report_df = pd.DataFrame(report).transpose().round(3)
    st.dataframe(report_df, use_container_width=True)


st.subheader("Risk and Customer Insights")

c1, c2 = st.columns(2)

with c1:
    st.write("**Risk Distribution**")
    risk_counts = filtered_df["Risk_Level"].value_counts()
    fig1,ax1 = plt.subplots()
    ax1.pie(risk_counts.values, labels=risk_counts.index, autopct="%1.1f%%")
    st.pyplot(fig1)

with c2:
    st.write("**Average Spend by Risk Level**")
    spend_by_risk = filtered_df.groupby("Risk_Level")["Total_Spend"].mean().reindex(["Low Risk", "Medium Risk", "High Risk"])
    fig2, ax2 = plt.subplots()
    ax2.bar(spend_by_risk.index, spend_by_risk.values)
    ax2.set_ylabel("Average Spend")
    st.pyplot(fig2)

c3, c4 = st.columns(2)

with c3:
    st.write("**Average Satisfaction by Risk Level**")
    sat_by_risk = filtered_df.groupby("Risk_Level")["Satisfaction_Score"].mean().reindex(["Low Risk", "Medium Risk", "High Risk"])
    fig3, ax3 = plt.subplots()
    ax3.bar(sat_by_risk.index, sat_by_risk.values)
    ax3.set_ylabel("Satisfaction Score")
    st.pyplot(fig3)

with c4:
    st.write("**Average Last Purchase Days by Risk Level**")
    last_purchase_by_risk = filtered_df.groupby("Risk_Level")["Last_Purchase_Days"].mean().reindex(["Low Risk", "Medium Risk", "High Risk"])
    fig4, ax4 = plt.subplots()
    ax4.bar(last_purchase_by_risk.index, last_purchase_by_risk.values)
    ax4.set_ylabel("Days Since Last Purchase")
    st.pyplot(fig4)

st.subheader("Top Drivers of Churn")

importance_df = pd.DataFrame({
    "Feature": feature_cols,
    "Importance": model.feature_importances_
}).sort_values("Importance", ascending=False)

fig5, ax5 = plt.subplots()
ax5.barh(importance_df["Feature"], importance_df["Importance"])
ax5.invert_yaxis()
st.pyplot(fig5)

st.subheader("Cutomser Explorer")

customer_ids = filtered_df["Customer_ID"].tolist()
selected_customer = st.selectbox("Select Customer ID", customer_ids)

customer_row = df[df["Customer_ID"] == selected_customer].iloc[0]

cx1, cx2, cx3 = st.columns(3)
cx2.metric("Churn Probability", f"{customer_row['Churn_Probability']*100:.1f}%")
cx3.metric("Risk Level", customer_row["Risk_Level"])
cx3.metric("Recommended Action", customer_row["Recommended_Action"])

customer_profile = pd.DataFrame(customer_row).rename(columns={customer_row.name: "Values"})
st.dataframe(customer_profile, use_container_width=True)

st.subheader("Why is this customer risky?")

reasons = []

if customer_row["Last_Purchase_Days"] > 80:
    reasons.append("Long time since last purchase")
if customer_row["Satisfaction_Score"] <= 5:
    reasons.append("Low satisfaction score")
if customer_row["Purchase_Frequency"] < 8:
    reasons.append("Low purchase frequency")
if customer_row["Support_Tickets"] >= 4:
    reasons.append("High support ticket volume")
if customer_row["Returns_Count"] >= 3:
    reasons.append("Frequent returns")

if reasons:
    for r in reasons:
        st.write(f"- {r}")
else:
    st.write("- Customer currently shows stable retention indicators.")

st.subheader("What-If Retention Simulator")

sim1, sim2, sim3, sim4 = st.columns(4)

new_satisfaction = sim1.slider("Satisfaction_Score", 1, 10, int(customer_row["Satisfaction_Score"]))
new_frequency = sim2.slider("Purchase Frequency", 1, 25, int(customer_row["Satisfaction_Score"]))
new_last_purchase = sim3.slider("Last Purchase Days", 1, 150, int(customer_row["Last_Purchase_Days"]))
new_support = sim4.slider("Support Tickets", 0, 8, int(customer_row["Support_Tickets"]))

sim_customer = {
    "Age": customer_row["Age"],
    "Gender": gender_map[customer_row["Gender"]],
    "Tenure_Months": customer_row["Tenure_Months"],
    "Total_Spend": customer_row["Total_Spend"],
    "Purchase_Frequency": new_frequency,
    "Last_Purchase_Days": new_last_purchase,
    "Discount_Usage_Pct": customer_row["Discount_Usage_Pct"],
    "Satisfaction_Score": new_satisfaction,
    "Support_Tickets": new_support,
    "Product_Category": category_map[customer_row["Product_Category"]],
    "City_Tier": city_map[customer_row["City_Tier"]],
    "Engagement_Score": customer_row["Engagement_Score"],
    "Returns_Count": customer_row["Returns_Count"]
}


sim_df = pd.DataFrame([sim_customer])
new_prob = model.predict_proba(sim_df)[0, 1]

old_prob = customer_row["Churn_Probability"]

sx1, sx2 = st.columns(2)
sx1.metric("Original Risk", f"{old_prob:.1f}%")
sx2.metric("Simulated Risk", f"{new_prob*100:.1f}", delta=f"{(new_prob-old_prob)*100:.1f}%")

st.subheader("High-Risk Customer Action Queue")

high_risk_table = filtered_df[filtered_df["Risk_Level"] == "High Risk"][
    [
        "Customer_ID", "Churn_Probability", "Satisfaction_Score",
        "Purchase_Frequency", "Last_Purchase_Days", "Recommended_Action"
    ]
].sort_values("Churn_Probability", ascending=False)

st.dataframe(high_risk_table, use_container_width=True)

st.subheader("Download Scored Dataset")

download_df = filtered_df.copy()
csv = download_df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download filtered customer scores as CSV",
    data=csv,
    file_name="customer_churn_scores.csv",
    mime="text/csv"
)


st.subheader("Executive Summary")

high_risk_pct = (filtered_df["Risk_Level"] == "High Risk").mean() * 100
top_driver = importance_df.iloc[0]["Feature"]

st.write(f"""
   - **{high_risk_pct:.1f}%** of filtered customers are currently classified as High Risk.
   - The strongest overall churn driver in the model is **{top_driver}**.
   - Customers with longer inactivity periods, lower satisfaction, and lower purchase frequency are more likely to churn.
   - The dashboard helps move from prediction to action by identifying whi is risky, why they are risky, and what intervention should happen next.      
""")

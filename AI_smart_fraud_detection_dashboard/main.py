import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

st.set_page_config(page_title="AI Smart Fraud Detection Dashboard", layout="wide")

st.title("AI Smart Fraud Detection Dashboard")
st.write("Advanced fraud detection dashboard with model comparison, risk scoring, and business insights.")

@st.cache_data
def load_data():
    return pd.read_csv("transaction.csv")

df  = load_data()

st.subheader("Dataset Preview")
st.dataframe(df)

st.sidebar.header("Filters")
location_filter = st.sidebar.multiselect("Location", df["Location"].unique(), default=df["Location"].unique())
device_filter = st.sidebar.multiselect("Device", df["Device"].unique(), default=df["Device"].unique())
type_filter = st.sidebar.multiselect("Transaction Type", df["Transaction_Type"].unique(), default=df["Transaction_Type"].unique())

filtered_df = df[
    (df["Location"].isin(location_filter)) &
    (df["Device"].isin(device_filter)) & 
    (df["Transaction_Type"].isin(type_filter))
]

st.subheader("Filtered Transactions")
st.dataframe(filtered_df)

ml_df = df.copy()
label_encoder = {}

categorical_cols = ["Location", "Device", "Transaction_Type","Transaction_Day"]

for col in categorical_cols:
    le = LabelEncoder()
    ml_df[col] = le.fit_transform(ml_df[col])
    label_encoder[col] = le

X = ml_df.drop(columns=["Transaction_ID", "Customer_ID", "Is_Fraud"])
y = ml_df["Is_Fraud"]

X_train, X_test, y_train, y_test = train_test_split(
    X,y, test_size=0.25, random_state=42, stratify=y
)

lr_model = LogisticRegression(max_iter=2000)
rf_model = RandomForestClassifier(n_estimators=100, random_state=42)

lr_model.fit(X_train, y_train)
rf_model.fit(X_train, y_train)

lr_pred = lr_model.predict(X_test)
rf_pred = rf_model.predict(X_test)

lr_pred = lr_model.predict(X_test)
rf_pred = rf_model.predict(X_test)

lr_acc = accuracy_score(y_test, lr_pred)
rf_acc = accuracy_score(y_test, rf_pred)

best_model = rf_model if rf_acc >= lr_acc else lr_model
best_model_name = "Random Forest" if rf_acc >= lr_acc else "Logistic Regression"

full_pred = best_model.predict(X)
full_prob = best_model.predict_proba(X)[:, 1]

results_df = df.copy()
results_df["Predicted_Fraud"] = full_pred
results_df["Fraud_Risk_Score"] = (full_prob * 100).round(2)

def risk_level(score):
    if score >= 75:
        return "High"
    elif score >= 40:
        return "Medium"
    return "Low"

results_df["Risk_Level"] = results_df["Fraud_Risk_Score"].apply(risk_level)

total_tx = len(results_df)
predicted_fraud =int(results_df["Predicted_Fraud"].sum())
fraud_rate = (predicted_fraud / total_tx) * 100
avg_risk = results_df["Fraud_Risk_Score"].mean()

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Transactions", total_tx)
col2.metric("Predicted Fraud Cases", predicted_fraud)
col3.metric("Fraud Rate", f"{fraud_rate:.1f}%")
col4.metric("Average Risk Score", f"{avg_risk:.1f}")

st.subheader("Model Comparison")
model_compare = pd.DataFrame({
    "Model" : ["Logistic Regression", "Random Forest"],
    "Accuracy": [lr_acc, rf_acc]
})
st.dataframe(model_compare)
st.success(f"Best Model Selected: {best_model_name}")

st.subheader("Predicted Fraud vs Non-Fraud")
fraud_counts = results_df["Predicted_Fraud"].value_counts().sort_index()

fig1, ax1 = plt.subplots()
ax1.bar(["Non-Fraud", "Fraud"], fraud_counts.values)
ax1.set_ylabel("Count")
ax1.set_title("Predicted Fraud Distribution")
st.pyplot(fig1)

st.subheader("Average Fraud Risk by Location")
location_risk = results_df.groupby("Location")["Fraud_Risk_Score"].mean()

fig3, ax3 = plt.subplots()
ax3.bar(location_risk.index, location_risk.values)
ax3.set_ylabel("Average Risk Score")
ax3.set_xlabel("Location Risk Analysis")
st.pyplot(fig3)

st.subheader("Fraud Risk Trend by Hour")
hour_risk = results_df.groupby("Time")["Fraud_Risk_Score"].mean()

fig4, ax4 = plt.subplots()
ax4.plot(hour_risk.index, hour_risk.values, marker="o")
ax4.set_xlabel("Hour of Day")
ax4.set_ylabel("Average Risk Score")
ax4.set_title("Fraud Risk by Transaction Time")
st.pyplot(fig4)

st.subheader("High Risk Transactions")
high_risk = results_df[results_df["Risk_Level"] == "High"]
st.dataframe(high_risk)

st.subheader("Feature Importance")
if best_model_name == "Random Forest":
    importance_df = pd.DataFrame({
        "Feature" : X.columns,
        "Importance": best_model.feature_importances_
    }).sort_values(by="Importance", ascending=False)

    fig5, ax5 = plt.subplots()
    ax5.barh(importance_df["Feature"], importance_df["Importance"])
    ax5.set_title("Random Forest Feature Importance")
    st.pyplot(fig5)
else:
    coef_df = pd.DataFrame({
        "Feature": X.columns,
        "Coefficient": best_model.coef_[0]
    }).sort_values(by="Coefficient", ascending=False)
    st.dataframe(coef_df)

st.subheader("Confusion Matrix")
cm = confusion_matrix(y_test, best_model.predict(X_test))
cm_df = pd.DataFrame(cm, index=["Actual Non-Fraud", "Actual Fraud"], columns=["Predicted Non-Fraud", "Predicted Fraud"])
st.dataframe(cm_df)

st.subheader("AI Business Insights")
highest_risk_location = location_risk.idxmax()
highest_risk_hour = hour_risk.idxmax()
avg_fraud_amount = results_df[results_df["Predicted_Fraud"] == 1]["Amount"].mean()

st.write(f"- The highest risk location is **{highest_risk_location}** based on average fruad score.")
st.write(f"- The highest fraud risk occurs around **hour {highest_risk_hour}**.")
st.write(f"- The average amount of predicted fraudulent transaction is **${avg_fraud_amount:.2f}**.")
st.write(f"- The selected best-performing model is **{best_model_name}**.")

st.subheader("Download Scored Results")
csv = results_df.to_csv(index=False).encode("utf-8")
st.download_button(
    label="Download Results as CSV",
    data=csv,
    file_name="fraud_scored_results.csv",
    mime="text/csv"
)

st.subheader("Classification Report")
report = classification_report(y_test, best_model.predict(X_test), output_dict=False)
st.text(report)
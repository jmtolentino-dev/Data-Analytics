import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score

st.set_page_config(page_title="AI CLV Dashboard", layout="wide")

st.title("AI Cutomer Lifetime Value + Retention Strategy Dashboard")
st.write("Upload a CSV to calculate CLV scores, predict future value, identify churn risk, and generate retention actions.")


def segment_customer(score):
    if score >= 75:
        return "High Value"
    elif score >= 40:
        return "Medium Value"
    return "Low Value"

def churn_risk_label(recency, frequency):
    if recency > 60 and frequency < 5:
        return "High Risk"
    elif recency > 30 and frequency < 8:
        return "Medium Risk"
    return "Low Risk"

def recommend_strategy(segment, churn_risk):
    if segment == "High Value" and churn_risk == "Low Risk":
        return "Reward with VIP perks, exvlusive offers, and loyalty programs."
    elif segment == "High Value" and churn_risk != "Low Risk":
        return "Prioritize retention with personalized outreach and premium incentives."
    elif segment == "Medium Value":
        return "Use targetted promotions, bundles, and cross-sell campaigns."
    else:
        return "Run re-engagement campaigns with discounts, reminders, and personalized offers."
    
def normalize_series(series, reverse=False):
    min_val = series.min()
    max_val = series.max()
    if max_val - min_val == 0:
        normalized = pd.Series([50] * len(series), index=series.index)
    else:
        normalized = ((series - min_val) / (max_val - min_val)) * 100
    if reverse:
        normalized = 100 - normalized
    return normalized

uploaded_file = st.file_uploader("Upload a customer CSV file", type=["csv"])

if uploaded_file is not None:
    try:
        df = pd.read_csv(uploaded_file, on_bad_lines='skip', encoding='utf-8')
    except:
        df = pd.read_csv(uploaded_file, on_bad_lines='skip', encoding='latin1')

    

    st.subheader("Dataset Preview")
    st.dataframe(df.head())

    required_cols = ["Customer_ID", "Recency", "Frequency","Monetary"]

    missing_cols = [col for col in required_cols if col not in df.columns]

    if missing_cols:
        st.error(f"Missing required columns: {' '.join(missing_cols)}")
    else:
        data = df.copy()

        for col in ["Recency", "Frequency", "Monetary"]:
            data[col] = pd.to_numeric(data[col], errors="coerce")
        data = data.dropna(subset=["Customer_ID","Recency", "Frequency", "Monetary"]).copy()


        if data.empty:
            st.error("No valid dta left after cleaning.")
        else:
            data["R_Score"] = normalize_series(data["Recency"], reverse=True)
            data["F_Score"] = normalize_series(data["Frequency"], reverse=False)
            data["M_Score"] = normalize_series(data["Monetary"], reverse=False)

        data["CLV_Score"] = (
            0.3 * data["R_Score"] + 
            0.3 * data["F_Score"] + 
            0.4 * data["M_Score"]
        ).round(2)

        data["Segment"] = data["CLV_Score"].apply(segment_customer)
        data["Churn_Risk"] = data.apply(
            lambda row: churn_risk_label(row["Recency"], row["Frequency"]), axis=1
        )
        
        data["Retention_Strategy"] = data.apply(
            lambda row: recommend_strategy(row["Segment"], row["Churn_Risk"]), axis=1
        )

        ml_features = ["Recency", "Frequency", "Monetary"]
        X = data[ml_features]
        y = data["CLV_Score"]

        if len(data) >= 10:
            X_train, X_test,y_train, y_test = train_test_split(
                X, y, test_size=0.2, random_state=42
            )

            model = RandomForestRegressor(n_estimators=100, random_state=42)
            model.fit(X_train, y_train)

            y_pred = model.predict(X_test)
            mae = mean_absolute_error(y_test, y_pred)
            r2 = r2_score(y_test, y_pred)

            data["Predicted_CLV"] = model.predict(X).round(2)
        else:
            model = RandomForestRegressor(n_estimators=100, random_state=42)
            model.fit(X, y)
            data["Predicted_CLV"] = model.predict(X).round(2)
            mae = None
            r2 = None

        st.sidebar.header("Filter Dashboard")

        selected_segments =st.sidebar.multiselect(
            "Select Segment",
            options=sorted(data["Segment"].unique()),
            default=list(sorted(data["Segment"].unique()))
        )

        selected_risk = st.sidebar.multiselect(
            "Select Churn Risk",
            options=sorted(data["Churn_Risk"].unique()),
            default=list(sorted(data["Churn_Risk"].unique()))
        )       

        filtered_data = data[
            (data["Segment"].isin(selected_segments)) &
            (data["Churn_Risk"].isin(selected_risk))
        ].copy()

        st.subheader("Key Performance Indicators")

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Customers", len(filtered_data))
        col2.metric("Average CLV Score", round(filtered_data["CLV_Score"].mean(), 2) if len(filtered_data) > 0 else 0)
        col3.metric("High Value Customers",int((filtered_data["Segment"] == "High Value").sum()))
        col4.metric("High Churn Risk", int((filtered_data["Churn_Risk"] == "High Risk").sum()))

        if mae is not None and r2 is not None:
            col5, col6 = st.columns(2)
            col5.metric("Model MAE", round(mae, 2))
            col6.metric("Model R²", round(r2, 2))

        
        st.subheader("Processed Customer Data")
        st.dataframe(filtered_data)

        if len(filtered_data) > 0:
            st.subheader("Customer Segment Distribution")
            fig1,ax1 = plt.subplots()
            seg_counts = filtered_data["Segment"].value_counts()
            ax1.pie(seg_counts, labels=seg_counts.index, autopct="%1.1f%%", startangle=90)
            ax1.set_title("Customer Segment Share")
            st.pyplot(fig1)

            st.subheader("Churn Risk Distribution")
            fig2,ax2 = plt.subplots()
            risk_counts = filtered_data["Churn_Risk"].value_counts()
            ax2.bar(risk_counts.index, risk_counts.values)
            ax2.set_title("Customers by Churn Risk")
            ax2.set_xlabel("Churn Risk")
            ax2.set_ylabel("Count")
            st.pyplot(fig2)

            st.subheader("CLV Score Distribution")
            fig3, ax3 = plt.subplots()
            ax3.hist(filtered_data["CLV_Score"], bins=10)
            ax3.set_title("Distribution of CLV Scores")
            ax3.set_xlabel("CLV Score")
            ax3.set_ylabel("Number of Customers")
            st.pyplot(fig3)

            st.subheader("Revenue by Segment")
            revenue_by_segment = filtered_data.groupby("Segment")["Monetary"].sum().reset_index()
            fig4, ax4 = plt.subplots()
            ax4.bar(revenue_by_segment["Segment"], revenue_by_segment["Monetary"])
            ax4.set_title("Revenue Contribution by Segment")
            ax4.set_xlabel("Segment")
            ax4.set_ylabel("Total Revenue")
            st.pyplot(fig4)

            st.subheader("Recency vs Frequency")
            fig5, ax5 = plt.subplots()
            ax5.scatter(filtered_data["Recency"], filtered_data["Frequency"])
            ax5.set_title("Customer Activity Pattern")
            ax5.set_xlabel("Recency")
            ax5.set_ylabel("Frequency")
            st.pyplot(fig5)

            st.subheader("Actual vs Predicted CLV")
            fig6, ax6 = plt.subplots()
            ax6.scatter(filtered_data["CLV_Score"], filtered_data["Predicted_CLV"])
            ax6.set_title("Actual vs Predicted CLV")
            ax6.set_xlabel("Acutal CLV Score")
            ax6.set_ylabel("Predicted CLV")

            st.subheader("Top 10 Customers")
            top_customers = filtered_data.sort_values(by="Predicted_CLV", ascending=False).head(10)
            st.dataframe(
                top_customers[
                    ["Customer_ID", "Recency", "Frequency", "Monetary", "CLV_Score", "Predicted_CLV", "Segment", "Churn_Risk"]
                ]
            )

            st.subheader("High Risk Customers")
            high_risk_customers = filtered_data[filtered_data["Churn_Risk"] == "High Risk"]

            if len(high_risk_customers) > 0:
                st.dataframe(
                    high_risk_customers[
                        ["Customer_ID", "Recency", "Frequency", "Monetary", "CLV_Score","Segment", "Retention_Strategy"]
                    ]
                )
            else:
                st.success("No high-risk customers found in the filtered data.")

            st.subheader("Feature Importance for CLV Prediction")
            feature_importance = pd.DataFrame({
                "Feature": ml_features,
                "Importance": model.feature_importances_
            }).sort_values(by="Importance", ascending=False)

            fig7, ax7 = plt.subplots()
            ax7.bar(feature_importance["Feature"], feature_importance["Importance"])
            ax7.set_title("Feature Importance")
            ax7.set_xlabel("Feature")
            ax7.set_ylabel("Importance")
            st.pyplot(fig7)

        else:
            st.warning("No data available for selected filters.")

        st.subheader("Download Results")
        csv = filtered_data.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="Download Filtered Results as CSV",
            data=csv,
            file_name="clv_dashboard_results.csv",
            mime="test/csv"
        )

else:
    st.info("Please upload a CSV file to begin.")

    st.markdown("""
    ### Required Columns
    Your CSV should contain at least these columns:
    - `Customer_ID`
    - `Recency`
    - `Frequency`
    - `Monetary`

    """)
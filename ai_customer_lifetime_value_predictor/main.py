import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import accuracy_score
import matplotlib.pyplot as plt

data = None
model = None
encoder = None
accuracy_result = ""

def generate_sample_data():
    np.random.seed(42)
    df = pd.DataFrame({
        "Recency" : np.random.randint(1, 100, 300),
        "Frequency": np.random.randint(1, 20, 300),
        "Monetary": np.random.randint(50, 200, 300),
        "Tenure": np.random.randint(1, 72, 300)
    })

    df["CLV"] = np.where(
        (df["Frequency"] > 12) & (df["Monetary"] > 1000),
        "High",
        np.where(
            (df["Frequency"] > 6) & (df["Monetary"] > 500),
            "Medium",
            "Low"
        )
    )

    return df

def load_csv():
    global data
    file_path =filedialog.askopenfilename(filetypes=[("CSV Files", "*.csv")])
    if not file_path:
        return
    
    try:
        data = pd.read_csv(file_path)
        preview_data()
        messagebox.showinfo("Success", "CSV loaded successfully.")
    except Exception as e:
        messagebox.showerror("Error", f"Failed to load CSV:\n{e}")


def use_sample_data():
    global data
    data = generate_sample_data()
    preview_data()
    messagebox.showinfo("Sample Data", "Sample dataset generated successfully.")

def preview_data():
    global tree, data
    for row in tree.get_children():
        tree.delete(row)

    if data is None:
        return
    
    tree["columns"]= list(data.columns)
    tree["show"] = "headings"

    for col in data.columns:
        tree.heading(col, text=col)
        tree.column(col, width=100)

    for _,row in data.head(10).iterrows():
        tree.insert("","end", values=list(row))

def train_model():
    global model, encoder, accuracy_result
    
    if data is None:
        messagebox.showwarning("Warning", "Please load or generate data first.")
        return
    
    required_cols = ["Recency", "Frequency", "Monetary", "Tenure", "CLV"]
    for col in required_cols:
        if col not in data.columns:
            messagebox.showerror("Missing Column", f"Column '{col}' is required.")
            return
    try:
        encoder = LabelEncoder()
        y = encoder.fit_transform(data["CLV"])
        X = data[["Recency", "Frequency", "Monetary", "Tenure"]]

        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )

        model = LogisticRegression(max_iter=300)
        model.fit(X_train,y_train)

        y_pred = model.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)
        accuracy_result = f"Model Accuracy: {accuracy:.2%}"
        accuracy_label.config(text=accuracy_result)

        messagebox.showinfo("Training Complete", accuracy_result)
    except Exception as e:
        messagebox.showwarning("Training Error", str(e))
        return
    

def predict_clv():
    if model is None or encoder is None:
        messagebox.showwarning("Warning", "Please train the model first.")
        return
    
    try:
        recency = float(recency_entry.get())
        frequency = float(frequency_entry.get())
        monetary = float(monetary_entry.get())
        tenure = float(tenure_entry.get())

        input_df = pd.DataFrame([{
            "Recency" :recency,
            "Frequency": frequency,
            "Monetary" : monetary,
            "Tenure" : tenure
        }])

        prediction = model.predict(input_df)[0]
        result = encoder.inverse_transform([prediction])[0]

        result_label.config(text=f"Predicted Customer Value: {result}")

    except ValueError:
        messagebox.showerror("Input Error", "Please enter valid numeric values.")
    except Exception as e:
        messagebox.showerror("Prediction Error", str(e))


def show_chart():
    if data is None or "CLV" not in data.columns: 
        messagebox.showwarning("Warning", "No data available to chart.")
        return
    
    counts = data["CLV"].value_counts()

    plt.figure(figsize=(6, 4))
    plt.bar(counts.index, counts.values)
    plt.title("Customer Lifetime Value Segments")
    plt.xlabel("Segment")
    plt.ylabel("Number of Customers")
    plt.tight_layout()
    plt.show()

root = tk.Tk()
root.title("AI Customer Lifetime Value Predictor")
root.geometry("950x650")
root.config(bg="#f4f6f8")

title_label = tk.Label(
    root,
    text="AI Customer Lifetime Value Predictor",
    font=("Arial", 18, "bold"),
    bg="#f4f6f8"
)

title_label.pack(pady=10)

button_frame = tk.Frame(root, bg="#f4f6f8")
button_frame.pack(pady=5)

ttk.Button(button_frame, text="Load CSV", command=load_csv).grid(row=0, column=0, padx=10)
ttk.Button(button_frame, text="Use Sample Data", command=use_sample_data).grid(row=0, column=1, padx=10)
ttk.Button(button_frame, text="Train Model", command=train_model).grid(row=0, column=2, padx=10)
ttk.Button(button_frame, text="Show Segment Chart", command=show_chart).grid(row=0, column=3, padx=10)

accuracy_label = tk.Label(root, text="Model Accuracy: Not trained yet", font=("Arial", 12), bg="#f4f6f8")
accuracy_label.pack(pady=8)

table_frame = tk.LabelFrame(root)
table_frame.pack(pady=10, fill="both", expand=True)

tree = ttk.Treeview(table_frame)
tree.pack(fill="both", expand=True)

predict_frame = tk.LabelFrame(root, text="Predict Customer Value", padx=10, pady=10)
predict_frame.pack(pady=10, fill="x", padx=20)

tk.Label(predict_frame, text="Recency").grid(row=0, column=0, padx=10, pady=5)
recency_entry = ttk.Entry(predict_frame)
recency_entry.grid(row=0, column=1, padx=10, pady=5)

tk.Label(predict_frame, text="Frequency").grid(row=0, column=2, padx=10, pady=5)
frequency_entry = ttk.Entry(predict_frame)
frequency_entry.grid(row=0, column=3, padx=10, pady=5)

tk.Label(predict_frame, text="Monetary").grid(row=1, column=0, padx=10, pady=5)
monetary_entry = ttk.Entry(predict_frame)
monetary_entry.grid(row=1, column=1, padx=10, pady=5)

tk.Label(predict_frame, text="Tenure").grid(row=1, column=2, padx=10, pady=5)
tenure_entry = ttk.Entry(predict_frame)
tenure_entry.grid(row=1, column=3, padx=10, pady=5)

ttk.Button(predict_frame, text="Predict", command=predict_clv).grid(row=2, column=0, columnspan=4, pady=10)

result_label = tk.Label(
    predict_frame,
    text="Predicted Customer Value: ",
    font=("Arial", 12, "bold"),
    fg="blue"
)
result_label.grid(row=3, column=0, columnspan=4, pady=5)
root.mainloop()

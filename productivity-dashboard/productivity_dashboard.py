import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import pandas as pd
import matplotlib.pyplot as plt
import json
import os
from datetime import datetime

DATA_FILE = "productivity_data.json"

class ProductivityApp:

    def __init__(self, root):
        self.root = root
        self.root.title("Personal Productivity Analytics Dashboard")
        self.root.geometry("600x500")

        self.create_widgets()
        self.load_data()

    def create_widgets(self):
        
        tk.Label(self.root, text="Date (YYYY-MM-DD)").pack(pady=5)
        self.date_entry = tk.Entry(self.root)
        self.date_entry.insert(0, datetime.today().strftime("%Y-%m-%d"))
        self.date_entry.pack()

        tk.Label(self.root, text="Category").pack(pady=5)
        self.category_box = ttk.Combobox(
            self.root,
            values=["Study", "Coding", "Gym", "Reading", "Other"]
        )

        self.category_box.pack()

        tk.Label(self.root, text="Hours Spent").pack(pady=5)
        self.hours_entry = tk.Entry(self.root)
        self.hours_entry.pack()

        tk.Button(self.root, text="Add Entry", command=self.add_entry).pack(pady=10)
        tk.Button(self.root, text="Show Analytics", command=self.show_analytics).pack(pady=5)
        tk.Button(self.root, text="Export CSV", command=self.export_csv).pack(pady=5)

        self.status_label = tk.Label(self.root, text="")
        self.status_label.pack(pady=10)
    
    def load_data(self):
        if os.path.exists(DATA_FILE):
            with open(DATA_FILE, "r") as f:
                self.data = json.load(f)
        else:
            self.data = []

    def save_data(self):
        with open(DATA_FILE, "w") as f:
            json.dump(self.data, f, indent=4)

    def add_entry(self):
        date = self.date_entry.get()
        category = self.category_box.get()
        hours = self.hours_entry.get()

        if not date or not category or not hours:
            messagebox.showerror("Error", "All fields are required!")
            return
        
        try:
            hours = float(hours)
        except:
            messagebox.showerror("Error", "Hours must be a number")
            return
        
        self.data.append({
            "date" : date,
            "category" : category,
            "hours": hours
        })

        self.save_data()

        self.status_label.config(text="Entry added successfully!")
        self.hours_entry.delete(0, tk.END)

    def show_analytics(self):

        if not self.data:
            messagebox.showinfo("Info", "No data available")
            return
        
        df = pd.DataFrame(self.data)

        # Convert date
        df["date"] = pd.to_datetime(df["date"])

        # Total hours per category
        category_summary = df.groupby("category")["hours"].sum()

        # Productivity score (custom KPI)
        productivity_score = round(df["hours"].mean(), 2)

        self.status_label.config(
            text = f"Productivity Score (Avg Hours): {productivity_score}"
        )

        #Bar Chart
        fig = plt.figure()
        ax1 = fig.add_subplot(2,1,1)
        category_summary.plot(kind="bar", ax=ax1)
        plt.title("Total Hours by Category")
        plt.xlabel("Category")
        plt.ylabel("Total Hours")
    

        # Line Chart Trend
        ax2 = fig.add_subplot(2, 1, 2)
        daily_summary = df.groupby("date")["hours"].sum()
        daily_summary.plot(ax=ax2)
        plt.title("Daily Productivity Trend")
        plt.xlabel("Date")
        plt.ylabel("Total Hours")
        
        plt.tight_layout()
        plt.show()

    def export_csv(self):

        if not self.data:
            messagebox.showinfo("Info", "No data to export")
            return
        df = pd.DataFrame(self.data)

        file_path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv")]
        )

        if file_path:
            df.to_csv(file_path, index=False)
            messagebox.showinfo("Success", "File exported sucessfully!")


if __name__ == "__main__":
    root = tk.Tk()
    app = ProductivityApp(root)
    root.mainloop()





        
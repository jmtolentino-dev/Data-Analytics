import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
import csv
from datetime import datetime, date
from collections import Counter

import matplotlib
matplotlib.use("TkAgg")
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

FILE_NAME = "insights.json"

def safe_float(x, field_name):
    try:
        return float(x)
    except Exception:
        raise ValueError(f"{field_name} must be a number.")

def safe_int(x, field_name):
    try:
        return int(x)
    except Exception:
        raise ValueError(f"{field_name} must be a whole number.")
    
class InsightsApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Personal Data Insights Dashboard")
        self.root.geometry("950x650")

        self.data  = self.load_data()

        self.create_ui()
        self.refresh_month_options()
        self.refresh_all_views()

    #----- Data --------
    def load_data(self):
        if not os.path.exists(FILE_NAME):
            return []
        try:
            with open(FILE_NAME, "r", encoding="utf-8") as f:
                data = json.load(f)
                if not isinstance(data, list):
                    return []
                return data
        except Exception:
            return []
        
    def save_data(self):
        with open(FILE_NAME, "w", encoding="utf-8") as f:
            json.dump(self.data,f, indent=4)


    #------- UI --------
    def create_ui(self):
        top = ttk.Frame(self.root, padding=10)
        top.pack(fill="x")

        #Inputs
        ttk.Label(top, text="Date (YYYY-MM-DD):").grid(row=0, column=0, sticky="w")
        self.date_var =tk.StringVar()
        self.date_entry = ttk.Entry(top, textvariable=self.date_var, width=18)
        self.date_entry.grid(row=0, column=1, padx=6, pady=4, sticky="w")

        ttk.Button(top, text="Today", command=self.set_today).grid(row=0, column=2, padx=6)

        ttk.Label(top, text="Study Hours:").grid(row=1, column=0, sticky="w")
        self.study_var = tk.StringVar()
        ttk.Entry(top, textvariable=self.study_var, width=18).grid(row=1, column=1, padx=6, pady=4, sticky="w")

        ttk.Label(top, text="Sleep Hours").grid(row=2, column=0, sticky="w")
        self.sleep_var = tk.StringVar()
        ttk.Entry(top, textvariable=self.sleep_var, width=18).grid(row=2, column=1, padx=6, pady=4, sticky="w")

        ttk.Label(top, text="Mood (1-10)").grid(row=1, column=2, sticky="w")
        self.mood_var = tk.StringVar()
        ttk.Entry(top, textvariable=self.mood_var, width=18).grid(row=1, column=3, padx=6, pady=4, sticky="w")

        ttk.Label(top, text="Productivity (1-10)").grid(row=2, column=2, sticky="w")
        self.prod_var = tk.StringVar()
        ttk.Entry(top, textvariable=self.prod_var, width=18).grid(row=2, column=3, padx=6, pady=4, sticky="w")

        # Filter - Buttons row
        ttk.Separator(self.root).pack(fill="x", padx=10, pady=6)

        mid = ttk.Frame(self.root, padding=10)
        mid.pack(fill="x")

        ttk.Label(mid, text="Filter Month:").grid(row=0, column=0, sticky="w")
        self.month_var = tk.StringVar(value="All")
        self.month_combo = ttk.Combobox(mid, textvariable=self.month_var, state="readonly", width=14)
        self.month_combo.grid(row=0, column=1, padx=6, sticky="w")
        self.month_combo.bind("<<ComboSelected>>", lambda e: self.refreh_all_views())

        ttk.Button(mid, text="Add Record", command=self.add_record).grid(row=0, column=2, padx=6)
        ttk.Button(mid, text="Export CSV", command=self.export_csv).grid(row=0, column=3, padx=6)
        ttk.Button(mid, text="Delete Last", command=self.delete_last).grid(row=0, column=4, padx=6)

        #Bottom layout
        bottom  = ttk.Frame(self.root, padding=10)
        bottom.pack(fill="both", expand=True)

        left = ttk.Frame(bottom)
        left.pack(side="left", fill="both", expand=False)

        ttk.Label(left, text="Summary").pack(anchor="w")
        self.summary_text = tk.Text(left, width=42, height=26)
        self.summary_text.pack(fill="y", expand=True)

        right = ttk.Frame(bottom)
        right.pack(side="left", fill="both", expand=True, padx=(10, 0))

        self.fig = Figure(figsize=(7.2, 5.2), dpi=100)
        self.ax_line = self.fig.add_subplot(211)
        self.ax_pie = self.fig.add_subplot(212)

        self.canvas = FigureCanvasTkAgg(self.fig, master=right)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

        self.set_today()

    def set_today(self):
        self.date_var.set(date.today().strftime("%Y-%m-%d"))

    #---- Filtering -----
    def refresh_month_options(self):
        months = set()
        for r in self.data:
            d = r.get("date", "")
            if len(d) >= 7:
                months.add(d[:7])
        options = ["All"] + sorted(months)
        self.month_combo["values"] = options
        if self.month_var.get() not in options:
            self.month_var.set("All")

    def filtered_data(self):
        choice = self.month_var.get()
        if choice == "All":
            return list(self.data)
        return [r for r in self.data if str(r.get("date", "")).startswith(choice)]

    #----- Actions ------
    def add_record(self):
        try:
            d_str = self.date_var.get().strip()
            datetime.strptime(d_str, "%Y-%m-%d")

            study = safe_float(self.study_var.get().strip(), "Study Hours")
            sleep = safe_float(self.sleep_var.get().strip(), "Sleep Hours")
            mood  = safe_int(self.mood_var.get().strip(), "Mood")
            prod  = safe_int(self.prod_var.get().strip(), "Productivity")

            if not (1 <= mood <= 10):
                raise ValueError("Mood must be between 1 and 10.")
            if not (1 <= prod <= 10):
                raise ValueError("Productivity must be between 1 and 10.")
            if study < 0 or sleep < 0:
                raise ValueError("Study/Sleep hours cannot be negative.")
            
            record = {
                "date" : d_str,
                "study" : study,
                "sleep" : sleep,
                "mood" : mood,
                "productivity" : prod
            }

            self.data.append(record)
            self.data.sort(key=lambda x : x.get("date", "9999-99-99"))

            self.save_data()
            self.refresh_month_options()
            self.refresh_all_views()

            messagebox.showinfo("Saved", "Record added successfully.")

        except Exception as e:
            messagebox.showerror("Error", str(e))

    def delete_last(self):
        if not self.data:
            messagebox.showwarning("Nothing to delete", "No records found.")
            return
        self.data.pop()
        self.save_data()
        self.refresh_month_options()
        self.refresh_all_views()
        messagebox.showinfo("Deleted", "Last record deleted")

    def export_csv(self):
        rows = self.filtered_data()
        if not rows:
            messagebox.showwarning("No Data", "No records to export for this filter.")
            return
        
        filename = "insights_export.csv" if self.month_var.get() == "All" else f"insights_{self.mont_var.get()}_export.csv"

        fieldnames = ["date", "study", "sleep", "mood", "productivity"]
        with open(filename, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for r in rows:
                writer.writerow({k: r.get(k, "") for k in fieldnames})

        messagebox.showinfo("Exported", f"CSV created: {filename}")

    #---- Metrics ---
    def compute_metrics(self, rows):
        if not rows:
            return None
        
        n = len(rows)
        avg_study = sum(r["study"] for r in rows) / n
        avg_sleep = sum(r["sleep"] for r in rows) / n
        avg_mood  = sum(r["mood"] for r in rows) / n
        avg_prod = sum(r["productivity"] for r in rows) / n

        prod_percent = (avg_prod / 10) * 100

        best = max(rows, key=lambda r : r["productivity"])
        goal = 7 #consistent goal
        consistent_days = sum(1 for r in rows if r["productivity"] >= goal)
        consistency_score = (consistent_days / n) * 100

        rows_sorted = sorted(rows, key=lambda r :r["date"])
        prods = [r["productivity"] for r in rows_sorted]

        improvement_text = "Not enough data for trend (need 14+ days)."
        if len(prods) >= 14:
            last7 = sum(prods[-7:]) / 7
            prev7 = sum(prods[-14:-7]) / 7
            diff = last7 - prev7
            if diff > 0.2:
                improvement_text = f"Improving ✅ (Last7 avg {last7:.2f} vs Prev7 avg{prev7:.2f})"
            elif diff < -0.2:
                improvement_text = f"Declining ⚠ (Last7 avg {last7:.2f} vs Prev7 avg{prev7:.2f})"
            else:
                improvement_text = f"Stable ➖ (Last7 avg {last7:.2f} vs Prev7 avg {prev7:.2f})"

        return {
            "n" :n,
            "avg_study" : avg_study,
            "avg_sleep" : avg_sleep,
            "avg_mood" : avg_mood,
            "avg_prod" : avg_prod,
            "prod_percent" : prod_percent,
            "best_day" : best["date"],
            "best_prod" : best["productivity"],
            "consistency_score": consistency_score,
            "improvement" : improvement_text,
            "goal" : goal,
            "consistent_days" : consistent_days
        }


    #--- Views -----
    def refresh_all_views(self):
        rows = self.filtered_data()

        self.summary_text.delete("1.0", tk.END)
        if not rows:
            self.summary_text.insert(tk.END, "No records for this filter.\n")
        else:
            metrics = self.compute_metrics(rows)
            self.summary_text.insert(tk.END, f"Filter: {self.month_var.get()}\n")
            self.summary_text.insert(tk.END, f"Total Records: {metrics['n']}\n\n")

            self.summary_text.insert(tk.END, f"Avg Study Hours: {metrics['avg_study']:.2f}\n")
            self.summary_text.insert(tk.END, f"Avg Sleep Hours: {metrics['avg_sleep']:.2f}\n")
            self.summary_text.insert(tk.END, f"Avg Mood: {metrics['avg_mood']:.2f}/10\n")
            self.summary_text.insert(tk.END, f"Avg Productivity %: {metrics['prod_percent']:.1f}%\n")

            self.summary_text.insert(
                tk.END,
                f"\nConsistency Score (Prod ≥ {metrics['goal']}) : {metrics['consistency_score']:.1f}% "
                f"({metrics['consistent_days']} days)\n"
            )

            self.summary_text.insert(
                tk.END,
                f"\nBest Day: {metrics['best_day']} ({metrics['best_prod']}/10\n)"
            )

            self.summary_text.insert(
                tk.END,
                f"\nTrend: {metrics['improvement']}\n"
            )

        self.update_charts(rows)

    def update_charts(self, rows):
        self.ax_line.clear()
        self.ax_pie.clear()

        if not rows:
            self.ax_line.set_title("Study Trend (No Data)")
            self.ax_pie.set_title("Productivity Distribution (No data)")
            self.canvas.draw()
            return
        
        rows_sorted = sorted(rows, key=lambda r: r["date"])
        dates = [r["date"] for r in rows_sorted]
        study = [r["study"] for r in rows_sorted]

        # Line chart (study)
        self.ax_line.plot(dates, study, marker="o")
        self.ax_line.set_title("Study Hours Trend")
        self.ax_line.set_ylabel("Hours")
        self.ax_line.tick_params(axis="x", labelrotation=45)

        buckets = []

        for r in rows_sorted:
            p = r["productivity"]
            if p <= 4:
                buckets.append("Low (1-4)")
            elif p <= 7:
                buckets.append("Medium (5-7)")
            else:
                buckets.append("High (8-10)")

        counts = Counter(buckets)
        labels = list(counts.keys())
        sizes = list(counts.values())

        self.ax_pie.pie(sizes, labels=labels, autopct="%1.0f%%")
        self.ax_pie.set_title("Productivity Distribution")

        self.fig.tight_layout()
        self.canvas.draw()

if __name__ == "__main__":
    root = tk.Tk()
    app = InsightsApp(root)
    root.mainloop()
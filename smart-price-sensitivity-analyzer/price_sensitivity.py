import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import pandas as pd

import matplotlib
matplotlib.use("TkAgg")
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

REQUIRED_COLS = ["Product", "Base_Price", "Base_Demand", "Elasticity", "Cost"]

class PriceSensitivityApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Smart Price Sensitivity Analyzer")
        self.geometry("980x620")
        self.minsize(940, 600)

        self.df = None
        self.current_file = None

        #-----Layout
        self.columnconfigure(0, weight=0) #Left panel
        self.columnconfigure(1, weight=1) #Chart panel
        self.rowconfigure(0, weight=1)

        self.left = ttk.Frame(self, padding=12)
        self.left.grid(row=0, column=0, sticky="nsw")
        self.left.columnconfigure(0, weight=1)

        self.right = ttk.Frame(self, padding=12)
        self.right.grid(row=0,column=1, sticky="nsew")
        self.right.columnconfigure(0, weight=1)
        self.right.rowconfigure(1, weight=1)

        self._build_left_panel()
        self._build_chart_panel()

    #---- UI Builders -----
    def _build_left_panel(self):
        title = ttk.Label(self.left, text="Pricing Simulator", font=("Segoe UI", 16, "bold"))
        title.grid(row=0, column=0, sticky="w", pady=(0,10))

        #File Controls
        file_frame = ttk.LabelFrame(self.left, text="Dataset", padding=10)
        file_frame.grid(row=1, column=0, sticky="ew", pady=(0,10))
        file_frame.columnconfigure(0 , weight=1)

        self.file_lbl = ttk.Label(file_frame, text="No file loaded" , foreground="#555" )
        self.file_lbl.grid(row=0, column=0, columnspan=3, sticky="w" , pady=(0,6))

        ttk.Button(file_frame, text="Load CSV", command=self.load_csv).grid(row=1, column=0, sticky="ew")
        ttk.Button(file_frame, text="Create Sample CSV", command=self.create_sample_csv).grid(row=1, column=1, padx=6, sticky="ew")
        ttk.Button(file_frame, text="Clear", command=self.clear_data).grid(row=1, column=2, sticky="ew")

        #Controls
        ctrl = ttk.LabelFrame(self.left, text="Simulation Controls", padding=10)
        ctrl.grid(row=2, column=0, sticky="ew", pady=(0, 10))
        ctrl.columnconfigure(0, weight=1)

        ttk.Label(ctrl, text="Product").grid(row=0 , column=0, sticky="w")
        self.product_var = tk.StringVar(value="")
        self.product_combo = ttk.Combobox(ctrl, textvariable=self.product_var, state="disabled")
        self.product_combo.grid(row=1, column=0, sticky="ew", pady=(2, 10))
        self.product_combo.bind("<<ComboboxSelected>>", lambda e: self.update_chart())

        #Price Change
        ttk.Label(ctrl, text="Price Change (%)").grid(row=2, column=0, sticky="w")
        slider_row = ttk.Frame(ctrl)
        slider_row.grid(row=3, column=0, sticky="ew", pady=(2, 8))
        slider_row.columnconfigure(0, weight=1)

        self.change_var = tk.DoubleVar(value=10.0)

        self.change_slider = ttk.Scale(
            slider_row, from_=-30, to=30, orient="horizontal",
            variable=self.change_var, command=self._on_slider_move
        )
        self.change_slider.grid(row=0, column=0, sticky="ew")

        self.change_entry = ttk.Entry(slider_row, width=8)
        self.change_entry.grid(row=0, column=1, padx=(8, 0))
        self.change_entry.insert(0, "10")

        ttk.Button(ctrl, text="Run Simulation", command=self.run_simulation).grid(row=4, column=0,sticky="ew", pady=(6, 0))
        ttk.Button(ctrl, text="Update Profit Curve", command=self.update_chart).grid(row=5,column=0, sticky="ew", pady=(6,0))

        #Results
        res = ttk.LabelFrame(self.left, text="Results", padding=10)
        res.grid(row=3, column=0, sticky="ew")
        res.columnconfigure(1, weight=1)

        self.out_price = ttk.Label(res, text="-")
        self.out_demand = ttk.Label(res, text="-")
        self.out_revenue = ttk.Label(res, text="-")
        self.out_profit = ttk.Label(res, text="-")

        ttk.Label(res, text="New Price:").grid(row=0, column=0, sticky="w", padx=(0,8), pady=2)
        self.out_price.grid(row=0, column=1, sticky="w",pady=2)

        ttk.Label(res, text="New Demand:").grid(row=1, column=0, sticky="w", padx=(0 ,8), pady=2)
        self.out_demand.grid(row=1, column=1, sticky="w", pady=2)

        ttk.Label(res, text="Revenue:").grid(row=2, column=0, sticky="w", padx=(0, 8), pady=2)
        self.out_revenue.grid(row=2, column=1, sticky="w", pady=2)

        ttk.Label(res, text="Profit:").grid(row=3, column=0, sticky="w", pady=2)
        self.out_profit.grid(row=3, column=1, sticky="w", pady=2)
    
    def _build_chart_panel(self):
        header = ttk.Label(self.right, text="Profit Sensitivity Curve", font=("Segoe UI", 14, "bold"))
        header.grid(row=0, column=0, sticky="w", pady=(0,8))

        chart_frame = ttk.Frame(self.right)
        chart_frame.grid(row=1, column=0, sticky="nsew")
        chart_frame.rowconfigure(0, weight=1)
        chart_frame.columnconfigure(0, weight=1)

        self.fig = Figure(figsize=(7, 4.5), dpi=100)
        self.ax = self.fig.add_subplot(111)
        self.ax.set_xlabel("Price Change (%)")
        self.ax.set_ylabel("Profit")
        self.ax.set_title("Load a CSV to view the curve")

        self.canvas = FigureCanvasTkAgg(self.fig, master=chart_frame)
        self.canvas.get_tk_widget().grid(row=0, column=0, sticky="nsew")
        self.canvas.draw()
    
    #---- Data / Actions -----
    def load_csv(self):
        path = filedialog.askopenfilename(
            title="Select pricing CSV",
            filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")]
        )
        if not path:
            return
        
        try:
            df = pd.read_csv(path)
        except Exception as e:
            messagebox.showerror("Load Error", f"Could not read CSV:\n{e}")
            return
        
        missing = set(REQUIRED_COLS) - set(df.columns)
        if missing:
            messagebox.showerror(
                "Invalid CSV",
                "Missing required columns:\n"
                + ", ".join(sorted(missing))
                + "\n\nRequired:\n"
                + ", ".join(REQUIRED_COLS)
            )
            return
        
        # Basic type cleanup
        try:
            df["Base_Price"] = pd.to_numeric(df["Base_Price"])
            df["Base_Demand"] = pd.to_numeric(df["Base_Demand"])
            df["Elasticity"] = pd.to_numeric(df["Elasticity"])
            df["Cost"] = pd.to_numeric(df["Cost"])
        except Exception as e:
            messagebox.showerror("Data Error", f"Columns must be numeric (except Product): \n{e}")
            return
        
        self.df = df
        self.current_file = path
        self.file_lbl.config(text=f"Loaded: {path.split('/')[-1]}")

        products = sorted(self.df["Product"].astype(str).unique().tolist())
        self.product_combo.config(state="readonly", values=products)
        self.product_var.set(products[0] if products else "")
        self.update_chart()

    def create_sample_csv(self):
        sample = pd.DataFrame({
            "Product" : ["Laptop", "Headphones", "Coffee Maker", "Smartphone", "Desk Chair"],
            "Base_Price" : [1200, 200, 150, 900, 300],
            "Base_Demand": [500, 1200, 800, 700, 600],
            "Elasticity": [-1.4, -1.8, -1.2, -1.6, -1.1],
            "Cost" : [800, 90, 70, 600, 150],
        })

        path = filedialog.asksaveasfilename(
            title="Save sample CSV as",
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv")]
        )

        if not path:
            return
        try:
            sample.to_csv(path, index=False)
            messagebox.showinfo("Saved", f"Sample CSV saved:\n{path}")
        except Exception as e:
            messagebox.showerror("Save Error", f"Could not save file:\n{e}")
    
    def clear_data(self):
        self.df = None
        self.current_file = None
        self.file_lbl.config(text="No file loaded")
        self.product_var.set("")
        self.product_combo.config(state="disabled", values=[])

        self._set_results("-", "-", "-", "-")

        self.ax.clear()
        self.ax.set_xlabel("Price Change (%)")
        self.ax.set_ylabel("Profit")
        self.ax.set_title("Load a CSV to view the curve")
        self.canvas.draw()

    def run_simulation(self):
        if self.df is None or not self.product_var.get():
            messagebox.showwarning("No Data", "Load a CSV and select a product first.")
            return
        
        try:
            pct = float(self.change_entry.get().strip())
        except ValueError:
            messagebox.showerror("Invalid Input", "Price Change (%) must be a number.")
            return
        
        product =  self.product_var.get()
        row = self.df[self.df["Product"].astype(str) == str(product)].iloc[0]

        base_price = float(row["Base_Price"])
        base_demand = float(row["Base_Demand"])
        elasticity = float(row["Elasticity"])
        cost = float(row["Cost"])

        new_price = base_price * (1 + pct / 100.0)
        demand_change_pct = elasticity * pct
        new_demand = base_demand * (1 + demand_change_pct / 100.0)

        new_demand = max(0.0, new_demand)

        revenue = new_price * new_demand
        profit = (new_price - cost) * new_demand

        self._set_results(
            f"${new_price:,.2f}",
            f"${int(round(new_demand)):,}",
            f"${revenue:,.2f}",
            f"${profit:,.2f}",
        )

        self.update_chart() # refresh curve and marker

    def update_chart(self):
        self.ax.clear()

        self.ax.set_xlabel("Price Change (%)")
        self.ax.set_ylabel("Profit")

        if self.df is None or not self.product_var.get():
            self.ax.set_title("Load a CSV to view the curve")
            self.canvas.draw()
            return
        product = self.product_var.get()
        row = self.df[self.df["Product"].astype(str) == str(product)].iloc[0]

        base_price = float(row["Base_Price"])
        base_demand = float(row["Base_Demand"])
        elasticity = float(row["Elasticity"])
        cost = float(row["Cost"])

        price_changes = list(range(-30, 31, 5))
        profits = []

        for change in price_changes:
            new_price = base_price * (1 + change / 100.0)
            demand_change_pct = elasticity * change
            new_demand = base_demand * (1 + demand_change_pct / 100.0)
            new_demand = max(0.0, new_demand)
            profit = (new_price - cost) * new_demand
            profits.append(profit)

        self.ax.plot(price_changes, profits)
        self.ax.set_title(f"Profit Sensitivity - {product}")

        try:
            current_pct = float(self.change_entry.get().strip())
            nearest = min(price_changes, key=lambda x: abs(x - current_pct))
            idx = price_changes.index(nearest)
            self.ax.scatter([nearest], [profits[idx]])
        except Exception:
            pass

        self.canvas.draw()
        
    def _on_slider_move(self, _value):
        v = float(self.change_var.get())
        self.change_entry.delete(0, tk.END)
        self.change_entry.insert(0, f"{v:.0f}")
    
    def _set_results(self, p, d, r, prof):
        self.out_price.config(text=p)
        self.out_demand.config(text=d)
        self.out_revenue.config(text=r)
        self.out_profit.config(text=prof)


if __name__=="__main__":
    app = PriceSensitivityApp()
    app.mainloop()
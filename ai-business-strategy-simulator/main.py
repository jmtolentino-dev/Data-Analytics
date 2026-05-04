import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import random
import csv
import matplotlib.pyplot as plt

history = []

def calculate_strategy(price, discount, cost_percent, segment):
    final_price = price * (1 - discount / 100)
    unit_cost = price * (cost_percent / 100)

    base_demand = 100

    if segment == "Budget":
        demand = base_demand + (discount * 2.8) - (price * 0.8)
    elif segment == "Regular":
        demand = base_demand + (discount * 1.8) - (price * 0.5)
    else:
        demand = base_demand + (discount * 0.5) - (price * 0.2)

    demand += random.randint(-8, 8)

    demand = max(10, int(demand))

    revenue =  final_price * demand
    profit = (final_price - unit_cost) * demand
    margin = ((final_price - unit_cost) / final_price * 100) if final_price > 0 else 0

    if profit > 3000 and demand > 90:
        label = "Excellent Strategy"
    elif profit > 1500:
        label = "Strong Strategy"
    elif profit > 500:
        label = "Moderate Strategy"
    else:
        label = "Weak Strategy"

    return {
        "segment" : segment,
        "price" : price,
        "discount" : discount,
        "final_price" : final_price,
        "demand" : demand,
        "revenue" : revenue,
        "profit" : profit,
        "margin" : margin,
        "label" : label
    }

def simulate():
    try:
        price = float(price_entry.get())
        discount = float(discount_entry.get())
        cost_percent = float(cost_entry.get())
        segment = segment_var.get()

        if segment == "":
            messagebox.showerror("Error", "Please select a customer segment.")
            return
        
        if price <= 0:
            messagebox.showerror("Error", "Price must be greater than 0.")
            return
        
        if not (0 <= discount <= 100):
            messagebox.showerror("Error", "Discount must be between 0 and 100.")
            return

        if not(0 <= cost_percent <= 100):
            messagebox.showerror("Error", "Cost % must be between 0 and 100.")
            return
        
        result = calculate_strategy(price, discount, cost_percent, segment)
        history.append(result)

        result_text.set(
            f"Segment: {result['segment']}\n"
            f"Final Price: ${result['final_price']:.2f}\n"
            f"Predicted Demand: {result['demand']}\n"
            f"Revenue: ${result['revenue']:.2f}\n"
            f"Profit: ${result['profit']:.2f}\n"
            f"Profit Margin: {result['margin']:.2f}%\n"
            f"Strateguy Rating: {result['label']}"
        )

        update_table()

    except ValueError:
        messagebox.showerror("Error", "Please enter valid numeric values.")



def ai_suggest():
    try:
        price = float(price_entry.get())
        cost_percent = float(cost_entry.get())

        best_result = None

        for segment in ["Budget", "Regular", "Premium"]:
            for discount in range(0, 41, 5):
                result = calculate_strategy(price, discount, cost_percent, segment)

                if best_result is None or result["profit"] > best_result["profit"]:
                    best_result = result

        suggestion_text.set(
            f"Best Strategy Found\n"
            f"Segment: {best_result['segment']}\n"
            f"Suggested Discount: {best_result['discount']}%\n"
            f"Expected Demand: {best_result['demand']:.2f}\n"
            f"Expected Revenue: {best_result['revenue']:.2f}"
            f"Expected Profit: {best_result['profit']:.2f}\n"
            f"AI Verdict: {best_result['label']}"
        )
    except ValueError:
        messagebox.showerror("Error", "Enter valid Price and Cost % first.")


def update_table():
    for row in tree.get_children():
        tree.delete(row)

    for i, item in enumerate(history, start=1):
        tree.insert(
            "",
            "end",
            values=(
                i,
                item["segment"],
                f"${item['final_price']:.2f}",
                item["demand"],
                f"${item['revenue']:.2f}",
                f"${item['profit']:.2f}",
                item["label"]
            )
        )

def show_chart():
    if not history:
        messagebox.showwarning("No Data", "Run at least one simulation first.")
        return
    
    profits = [item["profit"] for item in history]
    revenue = [item["revenue"] for item in history]
    runs = list(range(1, len(history) + 1))

    plt.figure(figsize=(9, 5))
    plt.plot(runs, profits, marker="o", label="Profit")
    plt.plot(runs, revenue, marker="s", label="Revenue")
    plt.xlabel("Simulation Run")
    plt.ylabel("Amount")
    plt.title("Revenue and Profit by Simulation Run")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.show()

def export_csv():
    if not history:
        messagebox.showwarning("No Data", "No simulation history to export.")
        return
    
    file_path = filedialog.asksaveasfilename(
        defaultextension=".csv",
        filetypes=[("CSV Files", "*.csv")],
        title="Save Simulation History"
    )

    if not file_path:
        return
    
    with open(file_path, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow([
            "Segment", "Base Price", "Discount %", "Final Price", 
            "Demand", "Revenue", "Profit", "Margin %", "Strategy Rating"
        ])

        for item in  history:
            writer.writerow([
                item["segment"],
                item["price"],
                item["discount"],
                round(item["final_price"], 2),
                item["demand"],
                round(item["revenue"],2),
                round(item["profit"], 2),
                round(item["margin"], 2),
                item["label"]
            ])
    messagebox.showinfo("Export Successful", "Simulation history exported successfully.")

def clear_histoty():
    history.clear()
    update_table()
    result_text.set("Run a simulation to see results.")
    suggestion_text.set("AI suggestion will appear here.")

root = tk.Tk()
root.title("AI Business Strategy Simulator")
root.geometry("1300x750")
root.configure(bg="#f4f6f8")

title_label = tk.Label(
    root, 
    text="AI Business Strategy Simulator",
    font=("Arial",20, "bold"),
    bg="#f4f6f8",
    fg="#1f2d3d"
)

title_label.pack(pady=10)

input_frame = tk.Frame(root, bg="white", bd=2, relief="groove")
input_frame.pack(padx=15, pady=10, fill="x")

tk.Label(input_frame, text="Base Price", font=("Arial", 11), bg="white").grid(row=0,column=0, padx=10, pady=10, sticky="w")
price_entry = tk.Entry(input_frame, font=("Arial", 11))
price_entry.grid(row=0, column=1, padx=10, pady=10, sticky="ew")

tk.Label(input_frame, text="Discount (%)", font=("Arial", 11), bg="white").grid(row=0,column=2, padx=10, pady=10, sticky="w")
discount_entry = tk.Entry(input_frame, font=("Arial", 11))
discount_entry.grid(row=0, column=3, padx=10, pady=10, sticky="ew")

tk.Label(input_frame, text="Cost (%)", font=("Arial", 11), bg="white").grid(row=1,column=0, padx=10, pady=10, sticky="w")
cost_entry = tk.Entry(input_frame, font=("Arial", 11))
cost_entry.grid(row=1, column=1, padx=10, pady=10, sticky="ew")

tk.Label(input_frame, text="Customer Segment", font=("Arial", 11), bg="white").grid(row=1,column=2, padx=10, pady=10, sticky="w")
segment_var = ttk.Combobox(input_frame, values=["Budget", "Regular", "Premium"], state="readonly", font=("Arial", 11))
segment_var.grid(row=1, column=3, padx=10, pady=10, sticky="ew")
segment_var.set("Regular")

button_frame = tk.Frame(root, bg="#f4f6f8")
button_frame.pack(pady=10)

tk.Button(button_frame, text="Run Simulation", font=("Arial", 11, "bold"), bg="#2e86de", fg="white", width=16, command=simulate).grid(row=0, column=0, padx=8)
tk.Button(button_frame, text="AI Suggest", font=("Arial", 11, "bold"), bg="#27ae60", fg="white", width=16, command=ai_suggest).grid(row=0, column=1, padx=8)
tk.Button(button_frame, text="Show Chart", font=("Arial", 11, "bold"), bg="#8e44ad", fg="white", width=16, command=show_chart).grid(row=0, column=2, padx=8)
tk.Button(button_frame, text="Export CSV", font=("Arial", 11, "bold"), bg="#d35400", fg="white", width=16, command=export_csv).grid(row=0, column=3, padx=8)
tk.Button(button_frame, text="Clear History", font=("Arial", 11, "bold"), bg="#c0392b", fg="white", width=16, command=clear_histoty).grid(row=0, column=4, padx=8)

result_frame =tk.Frame(root, bg="white", bd=2, relief="groove")
result_frame.pack(padx=15, pady=10, fill="x")

result_text = tk.StringVar()
result_text.set("Run a simulation to see reults.")
tk.Label(result_frame, textvariable=result_text, font=("Arial", 11), bg="white", justify="left").pack(anchor="w", padx=10, pady=8)

suggestion_text = tk.StringVar()
suggestion_text.set("AI suggestion will appear here.")
tk.Label(result_frame, text="AI Recommendation", font=("Arial", 13, "bold"), bg="white", fg="#1f2d3d").pack(anchor="w", padx=10, pady=(8,0))
tk.Label(result_frame, textvariable=suggestion_text, font=("Arial", 11, "bold"), bg="white", justify="left", fg="#145a32").pack(anchor="w", padx=10, pady=8)

table_frame = tk.Frame(root, bg="white", bd=2, relief="groove")
table_frame.pack(padx=15, pady=10, fill="both", expand=True)

tk.Label(table_frame, text="Simulation History", font=("Arial", 13, "bold"), bg="white", fg="#1f2d3d").pack(anchor="w", padx=10, pady=8)

columns = ("Run", "Segment", "Final Price", "Demand", "Revenue", "Profit", "Rating")
tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=12)

for col in columns:
    tree.heading(col, text=col)
    tree.column(col, width=120, anchor="center")

tree.pack(fill="both", expand=True, padx=10, pady=10)

root.mainloop()

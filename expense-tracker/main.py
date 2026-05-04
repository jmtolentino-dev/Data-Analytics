import csv
import os
from datetime import datetime
from collections import defaultdict

CSV_FILE = "exepenses.csv"
FIELDNAMES = ["date", "category", "description", "amount"]

#Ensure that CSV file exists
def ensure_csv_exists():
    if not os.path.exists(CSV_FILE):
        with open(CSV_FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
            writer.writeheader()

#Read expenses
def read_expenses():
    ensure_csv_exists()
    expenses = []
    with open(CSV_FILE, "r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                row["amount"] = float(row["amount"])
            except:
                row["amount"] = 0.0
            expenses.append(row)
    return expenses

#Add expenses
def add_expense():
    date_str = input("Date (YYYY-MM-DD) [leave blank for today]").strip()
    if not date_str:
        date_str = datetime.today().strftime("%Y-%m-%d")
    
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
    except ValueError:
        print("Invalid date format. Use YYYY-MM-DD.")
        return
    category = input("Category (e.g., Food, Transport, Bills): ").strip()
    description = input("Description: ").strip()
    amount_str = input("Amount: (eg., 12.50): ").strip()

    try:
        amount = float(amount_str)
    except ValueError:
        print("Invalid amount. Please enter a number.")
        return
    
    ensure_csv_exists()
    with open(CSV_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        writer.writerow({
            "date": date_str,
            "category": category,
            "description": description,
            "amount": f"{amount:.2f}",
        })
    
    print("✅ Expense added!")

#List expenses
def list_expenses(expenses):
    if not expenses: 
        print("No expenses found.")
        return
    
    print("\n--- Expenses ---")
    for i,e in enumerate(expenses, start=1):
        print(f"{i:>3}. {e['date']} | {e['category']:<12} | ${e['amount']:>7.2f} | {e['description']}")
    print("--------------------------------\n")

#Filter by category
def filter_by_category(expenses):
    cat = input("Enter category to filter: ").strip()
    filtered = [e for e in expenses if e["category"].lower() == cat.lower()]
    list_expenses(filtered)

#Filter by month
def filter_by_month(expenses):
    month = input("Enter month (YYYY-MM): ").strip()
    filtered = [e for e in expenses if e["date"].startswith(month)]
    list_expenses(filtered)

#Summary
def summary(expenses):
    if not expenses:
        print("No expenses to summarize.")
        return
    total = sum(e["amount"] for e in expenses)
    by_cat = defaultdict(float)

    for e in expenses:
        by_cat[e["category"]] += e["amount"]

    print("\n--- Summary ---")
    print(f"Total spending: ${total:.2f}\n")
    print("By category:")
    for cat, amt in sorted(by_cat.items(), key=lambda x : x[1], reverse=True):
        print(f" {cat:<12} ${amt:.2f}")
    print("--------------------------------\n")

#Chart by category
def chart_by_category(expenses):
    if not expenses:
        print("No expenses to chart.")
        return
    
    try:
        import matplotlib.pyplot as plt
    except ValueError:
        print("matplotlib not installed. Run: pip install matplotlib")
        return
    
    by_cat = defaultdict(float)
    for e in expenses:
        by_cat[e["category"]] += e["amount"]
    categories = list(by_cat.keys())
    amounts = list(by_cat.values())

    plt.figure()
    plt.bar(categories, amounts)
    plt.title("Spending by Category")
    plt.xlabel("Category")
    plt.ylabel("Amount")
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()
    plt.show()

#Menu
def menu():
    print("=== Expense Tracker ===")
    print("1) Add expense")
    print("2) List expenses")
    print("3) Filter by category")
    print("4) Filter by mony(YYYY-MM)")
    print("5) Summary")
    print("6) Chart spending by category")
    print("0) Exit")

#Main

def main():
    ensure_csv_exists()

    while True:
        menu()
        choice = input("Choose an option: ").strip()

        expenses = read_expenses()

        if choice == "1":
            add_expense()
        elif choice == "2":
            list_expenses(expenses)
        elif choice == "3":
            filter_by_category(expenses)
        elif choice == "4":
            filter_by_month(expenses)
        elif choice == "5":
            summary(expenses)
        elif choice == "6":
            chart_by_category(expenses)
        elif choice == "0":
            print("Thank you for using Personal Expense Tracker")
            break
        else:
            print("Invalid choice. Try again.")

if __name__ == "__main__":
    main()


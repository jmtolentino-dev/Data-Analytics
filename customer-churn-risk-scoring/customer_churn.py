import csv
import sys

def load_customers(filename):
    customers = []
    with open(filename, "r", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:

            customers.append({
                "customer_id" : int(row.get("customer_id", "0") or 0),
                "tenure" : int(row.get("tenure_months", "0") or 0),
                "monthly_spend" : float(row.get("monthly_spend", "0") or 0),
                "complaints" : int(row.get("complaints", "0") or 0),
                "last_login" : int(row.get("last_login_days", "0") or 0),
                "is_premium" : int(row.get("is_premium", "0") or 0),
            })

    return customers

def score_components(c):
    
    components = {}

    if c["tenure"] < 3:
        components["very_new_tenure"] = 30
    elif c["tenure"] < 6:
        components["new_tenure"] = 20
    elif c["tenure"] < 12:
        components["mid_tenure"] = 10
    else:
        components["tenure_ok"] = 0

    if c["monthly_spend"] < 30:
        components["very_low_spend"] = 25
    elif c["monthly_spend"] < 50:
        components["low_spend"] =15
    else:
        components["spend_ok"] = 0

    if c["complaints"] >= 4:
        components["many_complaints"] = 25
    elif c["complaints"] == 3:
        components["high_complaints"] = 20
    elif c["complaints"] == 2:
        components["some_complaints"] = 10
    else:
        components["complaints_ok"] = 0

    if c["last_login"] > 60:
        components["very_inactive"] = 25
    elif c["last_login"] > 30:
        components["inactive"] = 15
    elif c["last_login"] > 14:
        components["slightly_inactive"] = 7
    else:
        components["active_ok"] = 0

    components["not_premium"] = 10 if c["is_premium"] == 0 else 0

    max_points = 30 + 25 + 25 + 25 + 10
    return components, max_points

def churn_probability(normalized_score):

    prob = 0.05 + (normalized_score / 100.0) * 0.80

    if prob < 0.0:
        prob = 0.0
    if prob > 0.95:
        prob = 0.95
    return prob

def risk_category(score):
    if score >= 70:
        return "High Risk"
    if score >= 40:
        return "Medium Risk"
    return "Low Risk"

def top_drivers(component, top_n=3):
    items = [(k, v) for k,v in component.items() if v > 0]
    items.sort(key=lambda x:x[1], reverse=True)
    return items[:top_n]

def summarize(customers):
    total = len(customers)
    if total == 0:
        print("No customers found.")
        return

    avg_score = sum(c["risk_score"] for c in customers) / total
    total_rev_at_risk = sum(c["revenue_at_risk"] for c in customers)

    by_cat = {"High Risk": {"count":0,"rev": 0.0},
              "Medium Risk": {"count":0,"rev": 0.0},
              "Low Risk": {"count":0,"rev": 0.0}}

    for c in customers:
        cat = c["risk_category"]
        by_cat[cat]["count"] += 1
        by_cat[cat]["rev"] += c["revenue_at_risk"]

    customers_sorted = sorted(customers, key=lambda x: x["risk_score"], reverse=True)
    top3 = customers_sorted[:3]

    print("\n=============== CHURN ANALYTICS =============== ")
    print(f"Total customers: {total}")
    print(f"Average risk score: {avg_score:.2f}/100")
    print(f"Total revenue-at-risk (monthly): #{total_rev_at_risk:.2f}\n")

    print("Breakdown by risk category:")
    for cat in ["High Risk", "Medium Risk", "Low Risk"]:
        print(f"  {cat:<11} -> {by_cat[cat]['count'] > 3} customers |" 
              f"Rev-at-risk; {by_cat[cat]['rev']:.2f}")
        
    print("\nTop 3 highest-risk customers:")
    for c in top3:
        print(f" #{c['customer_id']} | Score {c['risk_score']:.1f} |"
              f"{c['risk_category']} | Rev-at-risk ${c['revenue_at_risk']:.2f}")
        
    print("=========================================\n")


def export_results(customers, filename):
    with open(filename, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            "customer_id",
            "risk_score",
            "risk_category",
            "churn_probability",
            "revenue_at_risk",
            "top_drivers"
        ])

        for c in customers:
            drivers_text = "; ".join([f"{name}:{pts}" for name, pts in c["top_drivers"]])
            writer.writerow([
                c["customer_id"],
                f"{c['risk_score']:.2f}",
                c["risk_category"],
                f"{c['churn_probability']:.3f}",
                f"{c['revenue_at_risk']:.2f}",
                drivers_text
            ])

def main():
    input_file = "customers.csv"
    output_file = "churn_results_level2.csv"

    if len(sys.argv) >= 2:
        input_file = sys.argv[1]
    if len(sys.argv) >= 3:
        output_file = sys.argv[2]

    customers = load_customers(input_file)

    for c in customers:
        components, max_points = score_components(c)
        raw_score = sum(components.values())

        normalized = (raw_score / max_points) * 100.0

        prob = churn_probability(normalized)
        rev_at_risk = c["monthly_spend"] * prob

        c["risk_score"] = normalized
        c["risk_category"] = risk_category(normalized)
        c["churn_probability"] = prob
        c["revenue_at_risk"] = rev_at_risk
        c["top_drivers"] = top_drivers(components, top_n=3)

        drivers_text = ", ".join([f"{d[0]}({d[1]})" for d in c["top_drivers"]]) or "none"
        print(f"Customer {c['customer_id']} -> Score {normalized:.1f} -> {c['risk_category']}" 
              f"| P(churn)={prob:.3f} | rev-at-risk=${rev_at_risk:.2f} \ Deivers: {drivers_text}")
        
    summarize(customers)
    export_results(customers, output_file)
    print(f"Exported: {output_file}")

if __name__ == "__main__":
    main()
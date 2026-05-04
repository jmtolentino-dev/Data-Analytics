import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import re

import matplotlib
matplotlib.use("TkAgg")
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

def generate_sample_survey(n=400, seed=42):
    rng = np.random.default_rng(seed)

    start = datetime.now() - timedelta(days=180)
    dates = [start  + timedelta(days=int(x)) for x in rng.integers(0, 181, size=n)]

    departments = rng.choice(
        ["Sales", "Operations", "IT", "HR", "Finance", "Customer Support"],
        size=n,
        p=[0.18, 0.22, 0.18, 0.12, 0.12, 0.18]
    )

    regions = rng.choice(
        ["Ontario", "Quebec", "Alberta", "BC", "Manitoba", "Atlantic"],
        size=n,
        p=[0.32, 0.22, 0.12, 0.14, 0.07, 0.13]
    )

    issue_category = rng.choice(
        ["Pay/Benefits", "Workload", "Management", "Tools/Systems", "Training", "Scheduling", "Other"],
        size=n,
        p=[0.14, 0.22, 0.18, 0.16, 0.12, 0.12, 0.06]
    )

    base = rng.normal(3.6, 0.55, size=n)
    issue_penalty = np.array([
        0.30 if c in ["Training"] else
        0.45 if c in ["Tools/Systems"] else
        0.55 if c in ["Workload"] else
        0.50 if c in ["Management"] else
        0.25 if c in ["Scheduling"] else
        0.20 if c in ["Pay/Benefits"] else
        0.10
        for c in issue_category
    ])

    dept_shift = np.array([
        -0.05 if d in ["Customer Support", "Operations"] else
        0.08 if d in ["IT", "Finance"] else
        0.00
        for d in departments
    ])

    satisfaction = np.clip(base - issue_penalty + dept_shift, 1.0,5.0)
    satisfaction_1_5 = np.rint(satisfaction).astype(int)

    recommend = np.clip((satisfaction * 2.1 + rng.normal(0, 1.5, size=n)) * 2, 0, 10)
    recommend_0_10 = np.rint(satisfaction).astype(int)

    tenure_months = np.clip(rng.normal(22, 18, size=n),0, 120)
    overtime_hours = np.clip(rng.normal(4, 3.5, size=n),0, 25)
    training_hours = np.clip(rng.normal(6, 4.5, size=n),0, 25)

    positive_phrases = [
        "great team", "supportive manager", "good tools", "clear goals", "love the culture",
        "smooth process", "helpful training", "good communication"
    ]
    negative_phrases = [
        "too much workload", "broken system", "poor management", "lack of training", 
        "bad scheduling", "slow tools", "unclear directions", "stressful environment"
    ]

    comments = []
    for i in range(n):
        p = rng.random()
        if satisfaction[i] >= 4 and p < 0.75:
            comments.append(rng.choice(positive_phrases))
        elif satisfaction[i] <= 2 and p < 0.75:
            comments.append(rng.choice(negative_phrases))
        else:
            comments.append(rng.choice(positive_phrases + negative_phrases + ["okay overall", "needs improvement"]))

    df = pd.DataFrame({
        "date" : [d.strftime("%Y-%m-%d") for d in dates],
        "department" : departments,
        "region" : regions,
        "satisfaction_1_5" : satisfaction_1_5,
        "recommend_0_10" : recommend_0_10,
        "issue_category" : issue_category,
        "tenure_months" : np.rint(tenure_months).astype(int),
        "overtime_hours" : np.round(overtime_hours, 1),
        "training_hours" : np.round(training_hours, 1),
        "comments" : comments
    })

    return df

# Text /Sentiment helpers
POS_WORDS = {
    "great", "good", "love", "helpful", "supportive", "smooth", "clear", "improved", "excellent", "happy"
}
NEG_WORDS = {
    "bad", "poor", "broken", "slow", "stress", "stressful", "unclear", "improved", "lack", "too", "workload", "issue"
}
STOPWORDS = {
    "the", "and", "or", "to", "of", "a", "in", "for", "on", "is", "it", "with", "this", "that", "overall"
}

def clean_text(s):
    s = str(s).lower()
    s = re.sub(r"[^a-z0-9\s]", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s

def sentiment_score(comment):
    txt = clean_text(comment)
    if not txt:
        return 0
    
    words = txt.split()
    pos = sum(1 for w in words if w in POS_WORDS)
    neg = sum(1 for w in words if w in NEG_WORDS)
    return pos - neg

def top_keywords(series, k=8):
    all_words = []
    for c in series.dropna().astype(str):
        txt = clean_text(c)
        if not txt:
            continue
        words = [w for w in txt.split() if w not in STOPWORDS and len(w) > 2]
        all_words.extend(words) 
    if not all_words:
        return []
    counts = pd.Series(all_words).value_counts()
    return list(counts.head(k).items())

class SueveyDashboarApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Survey Insight Dashboard")
        self.geometry("1200x750")
        self.minsize(1100, 700)

        self.df_raw = pd.DataFrame()
        self.df_filtered = pd.DataFrame()

        self.df_raw = pd.DataFrame()
        self.df_filtered = pd.DataFrame()

        self._build_ui()

    def _build_ui(self):
        self.columnconfigure(0, weight=0)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

        left = ttk.Frame(self, padding=10)
        left.grid(row=0, column=0, sticky="nsw")
        left.columnconfigure(0, weight=1)

        ttk.Label(left, text="Controls", font=("Segoe UI", 12, "bold")).grid(row=0, column=0, sticky="w")

        btn_row = ttk.Frame(left)
        btn_row.grid(row=1, column=0, sticky="ew", pady=(8, 10))
        btn_row.columnconfigure(0, weight=1)
        btn_row.columnconfigure(1, weight=1)

        ttk.Button(btn_row, text="Load CSV", command=self.load_csv).grid(row=0, column=0, sticky="ew", padx=(0,6))
        ttk.Button(btn_row, text="Generate Sample", command=self.generate_sample).grid(row=0, column=0, sticky="ew", padx=(0,6))
    
        ttk.Separator(left).grid(row=2, column=0, sticky="ew", pady=100)

        ttk.Label(left, text="Filters", font=("Segoe UI", 11, "bold")).grid(row=3, column=0, sticky="w")

        ttk.Label(left, text="Department").grid(row=4, column=0, sticky="w", pady=(8,0))
        self.dept_var = tk.StringVar(value="All")
        self.dept_combo = ttk.Combobox(left, textvariable=self.dept_var, state="readonly")
        self.dept_combo.grid(row=5, column=0, sticky="ew")

        ttk.Label(left, text="Region").grid(row=6, column=0, sticky="w", pady=(8,0))
        self.region_var = tk.StringVar(value="All")
        self.region_combo = ttk.Combobox(left, textvariable=self.region_var, state="readonly")
        self.region_combo.grid(row=7, column=0, sticky="ew")

        ttk.Label(left, text="Date Range (YYYY-MM-DD)").grid(row=8, column=0, sticky="w", pady=(10,0))
        date_frame = ttk.Frame(left)
        date_frame.grid(row=9, column=0, sticky="ew")
        date_frame.columnconfigure(0, weight=1)
        date_frame.columnconfigure(1, weight=1)

        self.start_var = tk.StringVar(value="")
        self.end_var = tk.StringVar(value="")
        ttk.Entry(date_frame, textvariable=self.start_var).grid(row=0, column=0, sticky="ew", padx=(0, 6))
        ttk.Entry(date_frame, textvariable=self.end_var).grid(row=0, column=1, sticky="ew", padx=(0, 6))

        action_frame = ttk.Frame(left)
        action_frame.grid(row=10, column=0, sticky="ew", pady=(10, 0))
        action_frame.columnconfigure(0, weight=1)
        action_frame.columnconfigure(1, weight=1)
        ttk.Button(action_frame, text="Apply Filters", command=self.apply_filters).grid(row=0, column=0, padx=(0,6))
        ttk.Button(action_frame, text="Reset", command=self.reset_filters).grid(row=0, column=1, sticky="ew")

        ttk.Separator(left).grid(row=11, column=0, sticky="ew", pady=10)

        ttk.Label(left, text="Filters", font=("Segoe UI", 11, "bold")).grid(row=12, column=0, sticky="w")

        export_frame = ttk.Frame(left)
        export_frame.grid(row=13, column=0, sticky="ew", pady=(8, 0))
        export_frame.columnconfigure(0, weight=1)
        export_frame.columnconfigure(1, weight=1)
        ttk.Button(export_frame, text="Export Filtered CSV", command=self.export_filtered).grid(row=0, column=0, padx=(0,6))
        ttk.Button(export_frame, text="Export Insights TXT", command=self.export_insights).grid(row=0, column=1, sticky="ew")

        ttk.Separator(left).grid(row=14, column=0, sticky="ew", pady=10)

        ttk.Button(left, text="Insights Summary", command=self.show_insight_summary).grid(row=15, column=0, sticky="ew")


        right = ttk.Frame(self, padding=10)
        right.grid(row=0, column=1, sticky="nsew")
        right.rowconfigure(2, weight=1)
        right.columnconfigure(0, weight=1)

        ttk.Label(left, text="Dashboard", font=("Segoe UI", 12, "bold")).grid(row=0, column=0, sticky="w")

        kpi = ttk.Frame(right)
        kpi.grid(row=1, column=0, sticky="ew", pady=(8, 10))
        for i in range(4):
            kpi.columnconfigure(i, weight=1)

        self.kpi_vars = {
            "responses" : tk.StringVar(value="Responses: -"),
            "avg_sat" : tk.StringVar(value="Avg Sat: -"),
            "nps" : tk.StringVar(value="NPS: -"),
            "top_issue" : tk.StringVar(value="Top Issue: -")
        }

        self._kpi_card(kpi, 0, self.kpi_vars["responses"])
        self._kpi_card(kpi, 1, self.kpi_vars["avg_sat"])
        self._kpi_card(kpi, 2, self.kpi_vars["nps"])
        self._kpi_card(kpi, 3, self.kpi_vars["top_issue"])


        main = ttk.Frame(right)
        main.grid(row=0, column=0, sticky="nsew")
        main.rowconfigure(0, weight=1)
        main.columnconfigure(0, weight=2)
        main.columnconfigure(1, weight=1)

        charts = ttk.Frame(main)
        charts.grid(row=0, column=0, sticky="nsew")
        charts.rowconfigure(0, weight=1)
        charts.rowconfigure(1, weight=1)
        charts.columnconfigure(0, weight=1)
        charts.columnconfigure(1, weight=1)

        self.fig1 = Figure(figsize=(5,3), dpi=100)
        self.ax1 = self.fig1.add_subplot(111)
        self.canvas1 = FigureCanvasTkAgg(self.fig1, master=charts)
        self.canvas1.get_tk_widget().grid(row=0, column=0, sticky="nsew", padx=(0,8), pady=(0, 8))


        self.fig2 = Figure(figsize=(5,3), dpi=100)
        self.ax2 = self.fig2.add_subplot(111)
        self.canvas2 = FigureCanvasTkAgg(self.fig2, master=charts)
        self.canvas2.get_tk_widget().grid(row=0, column=1, sticky="nsew", padx=(0,8), pady=(0, 8))

        self.fig3 = Figure(figsize=(5,3), dpi=100)
        self.ax3 = self.fig3.add_subplot(111)
        self.canvas3 = FigureCanvasTkAgg(self.fig3, master=charts)
        self.canvas3.get_tk_widget().grid(row=1, column=0, sticky="nsew", padx=(0,8), pady=(0, 8))

        self.fig4 = Figure(figsize=(5,3), dpi=100)
        self.ax4 = self.fig4.add_subplot(111)
        self.canvas4 = FigureCanvasTkAgg(self.fig4, master=charts)
        self.canvas4.get_tk_widget().grid(row=1, column=1, sticky="nsew", padx=(0,8), pady=(0, 8))

        insights = ttk.Frame(main)
        insights.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        insights.rowconfigure(2, weight=1)
        insights.columnconfigure(0, weight=1)

        ttk.Label(insights, text="Driver Analysis + Comments Insights", font=("Segoe UI", 11, "bold")).grid(row=0, column=0, sticky="w")

        self.insight_text = tk.Text(insights, wrap="word", height=12)
        self.insight_text.grid(row=2, column=0, sticky="nsew", pady=(8,0))
        self.insight_text.insert("1.0", "Load a CSV or generate sample data to see insights.\n")
        self.insight_text.configure(state="disabled")

        preview = ttk.Frame(right)
        preview.grid(row=3, column=0, sticky="nsew", padx=(10, 0))
        preview.columnconfigure(0, weight=1)

        ttk.Label(preview, text="Data Preview (Top 15 rows)", font=("Segoe UI", 10, "bold")).grid(row=0, column=0, sticky="w")

        self.tree = ttk.Treeview(preview, columns=(), show="headings", height=8)
        self.tree.grid(row=1, column=0, sticky="ew")

        scrollbar = ttk.Scrollbar(preview, orient="horizontal", command=self.tree.xview)
        scrollbar.grid(row=2, column=0, sticky="ew")
        self.tree.configure(xscrollcommand=scrollbar.set)

        self._refresh_filter_options()


    def _kpi_card(self, parent, col, var):
        frame  = ttk.Frame(parent, padding=10, relief="ridge")
        frame.grid(row=0, column=col, sticky="ew", padx=(0,8) if col < 3 else 0)
        lbl = ttk.Label(frame, textvariable=var, font=("Segoe UI", 10, "bold"))
        lbl.pack(anchor="w")

    def generate_sample(self):
        df = generate_sample_survey(n=500, seed=7)
        self.set_data(df, source_name="(Generated sample)")
     
    def load_csv(self):
        path = filedialog.askopenfilename(
            title="Select CSV file",
            filetypes=[("CSV files", "*.csv")]
        )
        if not path:
            return
        try:
            df = pd.read_csv(path)
            self.set_data(df, source_name=path)
        except Exception as e:
            messagebox.showerror("Load Error", f"Could not load CSV.\n\n{e}")
    
    def set_data(self, df, source_name=""):
        df = df.copy()

        required = {"date", "department", "region", "satisfaction_1_5", "recommend_0_10", "issue_category"}
        missing  = required -set(df.columns)
        if missing:
            messagebox.showerror(
                "Invalid CSV",
                "Missing required columns:\n\n"+"\n".join(sorted(missing)) 
            )
            return
        df["date"] = pd.to_datetime(df["date"], errors="coerce")
        df = df.dropna(subset=["date"])

        for col in ["satisfaction_1_5", "recommend_0_10"]:
            df[col] = pd.to_numeric(df[col], errors="coerce")
        df = df.dropna(subset=["satisfaction_1_5", "recommend_0_10"])

        df["satisfaction_1_5"] = df["satisfaction_1_5"].clip(1,5).round().astype(int)
        df["recommend_0_10"] = df["recommend_0_10"].clip(0,10).round().astype(int)

        df["month"] = df["date"].dt.to_period("M").dt.to_timestamp()
        df["dayofweek"] = df["date"].dt.dayofweek
        df["is_weekend"] = (df["dayofweek"] >= 5).astype(int)

        if "comments" in df.columns:
            df["sentiment_score"] = df["comments"].apply(sentiment_score)
        else:
            df["comments"] = ""
            df["sentiment_score"] = 0

        self.df_raw = df
        self.reset_filters()
        self.apply_filters()

        self.title(f"Survey Insight Dashboard - {source_name}")

    def _refresh_filter_options(self):
        if self.df_raw.empty:
            self.dept_combo["values"] ==["All"]
            self.region_combo["values"] = ["All"]
            self.dept_var.set("All")
            self.region_var.set("All")
            self.start_var.set("")
            self.end_var.set("")
            return
        
        depts =["All"] + sorted(self.df_raw["department"].dropna().astype(str).unique().tolist())
        regs =["All"] + sorted(self.df_raw["region"].dropna().astype(str).unique().tolist())

        self.dept_combo["values"] = depts
        self.region_combo["values"] = regs

        if self.dept_var.get() not in depts:
            self.dept_var.set("All")

        if self.region_var.get() not in regs:
            self.region_var.set("All")

        dmin = self.df_raw["date"].min()
        dmax = self.df_raw["date"].max()
        self.start_var.set(dmin.strftime("%Y-%m-%d"))
        self.end_var.set(dmin.strftime("%Y-%m-%d"))

    def reset_filters(self):
        self._refresh_filter_options()

    def apply_filters(self):
        if self.df_raw.empty:
            return
        df = self.df_raw.copy()

        dept = self.dept_var.get()
        if dept and dept != "All":
            df = df[df["department"].astype(str) == dept]

        reg = self.region_var.get()
        if reg and reg != "All":
            df =df[df["region"].astype(str) == reg]

        start_s = self.start_var.get().strip()
        end_s = self.end_var.get().strip()
        try:
            start_d = pd.to_datetime(start_s) if start_s else df["date"].min()
            end_d = pd.to_datetime(end_s) if end_s else df["date"].max()

            df = df[(df["date"] >= start_d) & (df["date"] <= end_d)]
        except Exception:
            messagebox.showwarning("Date Filer" , "Invalid date format. Use YYYY-MM-DD")

        self.df_filtered = df
        self.update_dashboard()


    def compute_nps(self, series_0_10):
        s = series_0_10.dropna().astype(int)
        if len(s) == 0:
            return None, None, None
        
        promoters = (s >= 9).mean() * 100
        detractors = (s <= 6).mean() * 100
        nps = promoters - detractors
        return nps, promoters, detractors
    
    def driver_analysis(self, df):
        if df.empty:
            return pd.DataFrame(columns=["driver", "corr_with_satisfaction", "notes"])
        
        target = "satisfaction_1_5"
        numeric = df.select_dtypes(include=[np.number]).copy()
        if target  not in numeric.columns:
            return pd.DataFrame(columns=["driver", "corr_with_satisfaction", "notes"])
        
        drivers = [c for c in numeric.columns if c != target]
        if not drivers:
            return pd.DataFrame(columns=["driver", "corr_with_satisfaction", "notes"])
        
        corrs = []
        for c in drivers:
            if numeric[c].nunique(dropna=True) < 2:
                continue
            corr= numeric[[target, c]].corr().iloc[0,1]
            if pd.isna(corr):
                continue
            note = "Positive driver (higher relates to higher satisfaction)" if corr > 0 else \
            "Negative driver (higher relates to lower satisfaction)"
            corrs.append((c, float(corr), note))

        out = pd.DataFrame(corrs, columns=["driver", "corr_with_satisfaction", "notes"])
        out["abs_corr"] = out["corr_with_satisfaction"].abs()
        out = out.sort_values("abs_corr", ascending=False).drop(columns=["abs_corr"]).head(8)
        return out

    def build_insight_summary_text(self,df):
        if df.empty:
            return "No data after filtering. Try widening filters."
        
        responses = len(df)
        avg_sat = df["satisfaction_1_5"].mean()
        nps, promoters, detractors = self.compute_nps(df["recommend_0_10"])
        top_issue = df["issue_category"].value_counts().head(1)

        lines = []
        lines.append(f"Summart for current filters:")
        lines.append(f"- Responses: {responses}")
        lines.append(f"- Avg satisfaction (1-5): {avg_sat:.2f}")

        if nps is not None:
            lines.append(f"- NPS: {nps:.1f} (Promoters: {promoters:.1f}%, Detractors: {detractors:.1f}%)")
        else:
            lines.append("- NPS: not available")

        if len(top_issue) > 0:
            lines.append(f"- Top issue category: {top_issue.index[0]} ({int(top_issue.iloc[0])} mentions)")

        monthly = df.groupby("month")["satisfaction_1_5"].mean().sort_index()
        if len(monthly) >= 2:
            change = monthly.iloc[-1] - monthly.iloc[0]
            directoion = "up" if change > 0.05 else "down" if change < -0.05 else "flat"
            lines.append(f"- Satisfaction trend (first-> last month): {directoion} ({change:+.2f})")

        drivers =self.driver_analysis(df)
        if not drivers.empty:
            lines.append("\nTop correlation-based drivers (not causation):")
            for _,r in drivers.iterrows():
                lines.append(f"- {r['driver']}: corr={r['corr_with_satisfaction']:+.2f}({r['notes']})")

        if "comments" in df.columns:
            avg_sent = df["sentiment_score"].mean()
            lines.append(f"\nComment sentiment (simple) avg score= {avg_sent:+.2f}")

            kws = top_keywords(df["comments"], k=8)
            if kws:
                kw_line = ", ".join([f"{w}({c})" for w,c in kws])
                lines.append(f"Top Keywords: {kw_line}")

        issue_share = df["issue_category"].value_counts(normalize=True).head(3) * 100
        if len(issue_share) > 0:
            lines.append("\nFocus area (top 3 issues by share):")
            for issue, pct in issue_share.items():
                lines.append(f"- {issue}: {pct:.1f}%")
        
        return "\n".join(lines)
    
    def update_dashboard(self):
        df = self.df_filtered

        if df.empty:
            self.kpi_vars["responses"].set("Responses: 0")
            self.kpi_vars["avg_sat"].set("Avg Sat: -")
            self.kpi_vars["nps"].set("NPS: -")
            self.kpi_vars["top_issue"].set("Top Issue: -")
        else:
            self.kpi_vars["responses"].set(f"Responses: {len(df)}")
            self.kpi_vars["avg_sat"].set(f"Avg Sat: {df['satisfaction_1_5'].mean():.2f}")

            nps, _, _ = self.compute_nps(df["recommend_0_10"])
            self.kpi_vars["nps"].set("NPS: -" if nps is None else f"NPS: {nps:.1f}")

            top_issue = df["issue_category"].value_counts().head(1)
            self.kpi_vars["top_issue"].set(
                "Top Issues: -" if top_issue.empty else f"Top issue: {top_issue.index[0]}"
            )

        self.ax1.clear()
        self.ax1.set_title("Satisfaction Distribution (1-5)")
        if not df.empty:
            counts = df["satisfaction_1_5"].value_counts().sort_index()
            x = counts.index.astype(int).tolist()
            y = counts.values.tolist()
            self.ax1.bar(x, y)
            self.ax1.set_xticks([1,2,3,4,5])
        self.canvas1.draw()

        self.ax2.clear()
        self.ax2.set_title("Satisfaction Trend (Monthly Avg)")
        if not df.empty:
            monthly = df.groupby("month")["satisfaction_1_5"].mean().sort_index()
            self.ax2.plot(monthly.index, monthly.values, marker="o")
            self.ax2.tick_params(axis="x", rotation=30)
        self.canvas2.draw()

        self.ax3.clear()
        self.ax3.set_title("Top Issue Categories")
        if not df.empty:
            top = df["issue_category"].value_counts().head(6)
            self.ax3.bar(top.index.astype(str), top.values)
            self.ax3.tick_params(axis="x", rotation=25)
        self.canvas3.draw()

        self.ax4.clear()
        self.ax4.set_title("Recommend vs Satisfaction")
        if not df.empty:
            x = df["satisfaction_1_5"].astype(float).values
            y = df["recommend_0_10"].astype(float).values
           
            xj = x + np.random.default_rng(0).normal(0, 0.06, size=len(x))
            yj = y + np.random.default_rng(1).normal(0, 0.12, size=len(y))

            self.ax4.scatter(xj, yj,s=10, alpha=0.7)
            self.ax4.set_xlabel("Satisfaction (1-5)")
            self.ax4.set_ylabel("Recommend (0-10)")
            self.ax4.set_xlim(0.6, 5.4)
            self.ax4.set_ylim(-0.5, 10.5)
        self.canvas4.draw()

        summary = self.build_insight_summary_text(df)
        self.insight_text.configure(state="normal")
        self.insight_text.delete("1.0" , "end")
        self.insight_text.insert("1.0" , summary)
        self.insight_text.configure(state="disabled")

        self.update_preview_table(df)

    def update_preview_table(self,df):
        self.tree.delete(*self.tree.get_children())

        if df.empty:
            self.tree["columns"] = ("info",)
            self.tree.heading("info", text="Info")
            self.tree.column("info", width=600, anchor="w")
            self.tree.insert("", "end", values=("No data to display.", ))
            return
        
        preview = df.head(15).copy()

        cols = preview.columns.tolist()
        self.tree["columns"] = cols
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=120, anchor="w")

        for _, row in preview.iterrows():
            vals = []
            for c in cols:
                v = row[c]
                if isinstance(v, (pd.Timestamp, datetime)):
                    vals.append(v.strftime("%Y-%m-%d"))
                else:
                    vals.append(str(v))
            self.tree.insert("", "end", values=vals)

    def export_filtered(self):
        if self.df_filtered.empty:
            messagebox.showinfo("Export", "No filtered data to export.")
            return
        path = filedialog.asksaveasfilename(
            title="Save filtered CSV",
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")]
        )

        if not path:
            return
        try:
            out = self.df_filtered.copy()

            out["date"] = out["date"].dt.strftime("%Y-%m-%d")
            out.to_csv(path, index=False)
            messagebox.showinfo("Export", f"Saved:\n{path}")
        except Exception as e:
            messagebox.showerror("Export Error", str(e))

    def export_insights(self):
        if self.df_filtered.empty:
            messagebox.showinfo("Export", "No filtered data to export.")
            return
        path = filedialog.asksaveasfilename(
            title="Save filtered text",
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt")]
        )

        if not path:
            return
        try:
            txt = self.build_insight_summary_text(self.df_filtered)
            with open(path, "w", encoding="utf-8") as f:
                f.write(txt)
            messagebox.showinfo("Export", f"Saved:\n{path}")
        except Exception as e:
            messagebox.showerror("Export Error", str(e))
                         
    def show_insight_summary(self):
        if self.df_filtered.empty:
            messagebox.showinfo("Insight Summary", "No data to summarize")
            return
        
        txt = self.build_insight_summary_text(self.df_filtered)

        win = tk.Toplevel(self)
        win.title("Insights Summary")
        win.geometry("700x500")

        t = tk.Text(win, wrap="word")
        t.pack(fill="both", expand=True, padx=10, pady=10)
        t.insert("1.0", txt)

        btn = ttk.Button(win, text="Close", command=win.destroy)
        btn.pack(pady=(0,10))

if __name__ == "__main__":
    app = SueveyDashboarApp()
    app.mainloop()


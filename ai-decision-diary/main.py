import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
from datetime import datetime
from collections import Counter, defaultdict
import matplotlib.pyplot as plt  


DATA_FILE = "decision_diary_data.json"

class AIDecisionDiary:
    def __init__(self, root):
        self.root  = root
        self.root.title("AI Decision Diary")
        self.root.geometry("1200x760")
        self.root.configure(bg="#f4f6f8")

        self.decisions = []
        self.load_data()

        self.create_styles()
        self.create_ui()
        self.refresh_table()
        self.update_insights()

    def create_styles(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure("TLabel", font=("Arial", 11), background="#f4f6f8")
        style.configure("Header.TLabel", font=("Arial", 20, "bold"), background="#f4f6f8", foreground="#1f2937")
        style.configure("SubHeader.TLabel", font=("Arial", 12, "bold"), background="#f4f6f8", foreground="#374151")

        style.configure("TButton", font=("Arial", 10, "bold"), padding=8)
        style.configure("TEntry", padding=5)
        style.configure("TCombobox", padding=5)
        style.configure("Treeview.Heading", font=("Arial", 10, "bold"))
        style.configure("Treeview", font=("Arial", 10), rowheight=24)

    def create_ui(self):
        header = ttk.Label(self.root, text="AI Decisions Diary", style="Header.TLabel")
        header.pack(pady=10)
    
        main_frame = tk.Frame(self.root, bg="#f4f6f8")
        main_frame.pack(fill="both", expand=True, padx=15, pady=10)

        left_frame = tk.Frame(main_frame, bg="white", bd=1, relief="solid")
        left_frame.pack(side="left", fill="y", padx=(0,10))

        right_frame = tk.Frame(main_frame, bg="white", bd=1, relief="solid")
        right_frame.pack(side="right", fill="both", expand=True)

        self.create_form(left_frame)
        self.create_right_panel(right_frame)
    
    def create_form(self, parent):
        form_title = ttk.Label(parent, text="Add New Decision", style="SubHeader.TLabel")
        form_title.pack(pady=10)

        form = tk.Frame(parent, bg="white")
        form.pack(padx=15, pady=10, fill="y")

        ttk.Label(form, text="Decision Title").grid(row=0, column=0, sticky="w", pady=5)
        self.title_entry = ttk.Entry(form, width=32)
        self.title_entry.grid(row=1, column=0, pady=5)

        ttk.Label(form, text="Category").grid(row=2, column=0, sticky="w", pady=5)
        self.category_combo = ttk.Combobox(
            form,
            values=["Health", "Finance", "Career", "Study", "Personal","Relationship", "Productivity" ],
            state="readonly",
            width=29
        )
        self.category_combo.grid(row=3, column=0, pady=5)
        self.category_combo.set("Health")

        ttk.Label(form, text="Options Considered").grid(row=4, column=0, sticky="w", pady=5)
        self.options_entry = ttk.Entry(form, width=32)
        self.options_entry.grid(row=5, column=0, pady=5)

        ttk.Label(form, text="Final Decision").grid(row=6, column=0, sticky="w", pady=5)
        self.final_decision_entry = ttk.Entry(form, width=32)
        self.final_decision_entry.grid(row=7, column=0, pady=5)

        ttk.Label(form, text="Confidence Level (1-5)").grid(row=8, column=0, sticky="w", pady=5)
        self.confidence_combo = ttk.Combobox(form, values=[1,2,3,4,5], state="readonly", width=29)
        self.confidence_combo.grid(row=9, column=0, pady=5)
        self.confidence_combo.set(3)

        ttk.Label(form, text="Mood Before Decision").grid(row=10, column=0, sticky="w", pady=5)
        self.mood_combo = ttk.Combobox(
            form,
            values=["Happy", "Calm", "Focused", "Tired", "Stressed", "Sad", "Excited", "Confused"],
            state="readonly",
            width=29
        )
        self.mood_combo.grid(row=11, column=0, pady=5)
        self.mood_combo.set("Calm")

        ttk.Label(form, text="Outcome Quality").grid(row=12, column=0, sticky="w", pady=5)
        self.outcome_combo = ttk.Combobox(
            form,
            values=["Good", "Neutral", "Bad"],
            state="readonly",
            width=29
        )
        self.outcome_combo.grid(row=13, column=0, pady=5)
        self.outcome_combo.set("Good")

        ttk.Label(form, text="Notes").grid(row=14, column=0, sticky="w", pady=5)
        self.notes_text = tk.Text(form, width=30, height=6, font=("Arial", 10))
        self.notes_text.grid(row=15, column=0, pady=5)

        button_frame = tk.Frame(form, bg="white")
        button_frame.grid(row=16, column=0, pady=15)

        ttk.Button(button_frame, text="Add Decisions", command=self.add_decision).grid(row=0, column=0, padx=5)
        ttk.Button(button_frame, text="Clear", command=self.clear_form).grid(row=0, column=1, padx=5)
        ttk.Button(button_frame, text="Delete Selected", command=self.delete_selected).grid(row=2, column=1, padx=5)

        chart_frame = tk.Frame(parent, bg="white")
        chart_frame.pack(padx=15, pady=10, fill="x")

        ttk.Button(chart_frame, text="Category Chart", command=self.show_category_chart).pack(fill="x", pady=4)
        ttk.Button(chart_frame, text="Outcome Chart", command=self.show_outcome_chart).pack(fill="x", pady=4)
        ttk.Button(chart_frame, text="Confidence Trend", command=self.show_confidence_chart).pack(fill="x", pady=4)
        ttk.Button(chart_frame, text="Mood vs Outcome", command=self.show_mood_chart).pack(fill="x", pady=4)

    def create_right_panel(self, parent):
        top_frame = tk.Frame(parent, bg="white")
        top_frame.pack(fill="both", expand=True, padx=10, pady=10)

        table_title = ttk.Label(top_frame, text="Decision Records", style="SubHeader.TLabel")
        table_title.pack(anchor="w", pady=(0,8)) 

        columns = ("Date", "Title", "Category", "Confidence", "Mood", "Outcome")
        self.tree = ttk.Treeview(top_frame, columns=columns, show="headings", height=16)

        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=120)
        
        self.tree.column("Title", width=120)
        self.tree.pack(fill="both", expand=True)
        
        scrollbar = ttk.Scrollbar(top_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.place(relx=1, rely=0, relheight=1, anchor="ne")

        bottom_frame = tk.Frame(parent, bg="#f9fafb", bd=1, relief="solid")
        bottom_frame.pack(fill="x", padx=10, pady=(0,10))

        ttk.Label(bottom_frame, text="AI Insights & Patter Detection", style="SubHeader.TLabel").pack(anchor="w", padx=10, pady=8)

        self.insight_text = tk.Text(bottom_frame, height=12, wrap="word", font=("Arial", 10), bg="#f9fafb")
        self.insight_text.pack(fill="both", expand=True, padx=10, pady=(0,10))
        self.insight_text.config(state="disabled")
    
    def add_decision(self):
        title = self.title_entry.get().strip()
        category = self.category_combo.get()
        options = self.options_entry.get().strip()
        final_decision = self.final_decision_entry.get().strip()
        confidence = self.confidence_combo.get()
        mood = self.mood_combo.get()
        outcome = self.outcome_combo.get()
        notes = self.notes_text.get("1.0", "end").strip()

        if not title:
            messagebox.showwarning("Missing Field", "Please enter a decision title.")
            return
        if not final_decision:
            messagebox.showwarning("Missing Field", "Please enter the final decision.")
            return
        
        try:
            confidence = int(confidence)
        except ValueError:
            messagebox.showwarning("Invalid Input", "Confidence must be a number from 1 to 5.")
            return
        
        entry = {
            "date" : datetime.now().strftime("%Y-%m-%d %H:%M"),
            "day_name": datetime.now().strftime("%A"),
            "title" : title,
            "category" : category,
            "options_considered": options,
            "final_decision" : final_decision,
            "confidence" : confidence,
            "mood" : mood,
            "outcome": outcome,
            "notes" : notes,
            "ai_feedback" : self.generate_feedback(confidence, mood, outcome, category)
        }

        self.decisions.append(entry)
        self.save_data()
        self.refresh_table()
        self.update_insights()
        self.clear_form()

        messagebox.showinfo("Success", "Decision added successfully.")
    
    def generate_feedback(self, confidence, mood, outcome, category):
        feedback = []

        if confidence <= 2:
            feedback.append("Low-confidence decision. Try gathering more information before choosing.")
        elif confidence >= 4:
            feedback.append("Strong confidence detected. You seem clear about this decision.")
        
        if mood == "Stressed":
            feedback.append("Stress may affect judgement. Consider psugin before making important decision.")
        elif mood == "Tire":
            feedback.append("Fatigue can reduce decision quality. Rest may help with better choice.")
        elif mood == "Focused":
            feedback.append("Focused mood usually supports better decision-making.")
        elif mood == "Calm":
            feedback.append("Calm emotional state is a strong condition for balanced decisions.")

        if outcome == "Bad":
            feedback.append("Outcome was not ideal. Review what signals you may have missed.")
        elif outcome == "Good":
            feedback.append("Positive outcome. This is a useful decision pattern to repeat.")
        
        if category == "Finance":
            feedback.append("Financial choice benefit from comparison, budgeting, and delayed impulse.")
        elif category == "Health":
            feedback.append("Health decisions often improve when tied to routune and consistency.")
        elif category == "Career":
            feedback.append("Career decisions improve with long-term thinking and skill alignment.")
        elif category == "Study":
            feedback.append("Study choices are strongest when linked to schedule and deadlines.")

        return " ".join(feedback)
    
    def refresh_table(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        for i, item in enumerate(self.decisions):
            self.tree.insert("", "end", iid=str(i), values=(
                item.get("date", ""),
                item.get("title", ""),
                item.get("category", ""),
                item.get("confidence", ""),
                item.get("mood", ""),
                item.get("outcome", "")
            ))

    def update_insights(self):
        insights = self.generate_insights()

        self.insight_text.config(state="normal")
        self.insight_text.delete("1.0", "end")
        self.insight_text.insert("1.0", insights)
        self.insight_text.config(state="disabled")
    
    def generate_insights(self):
        if not self.decisions:
            return "No decisions recorded yet.\n\nStart adding decisions to unlock AI insights, patterns, and recommendation."
        
        lines = []
        total = len(self.decisions)
        lines.append("Total decisions recorded: {total}")

        category_counts = Counter(d["category"] for d in self.decisions)
        most_common_category = category_counts.most_common(1)[0]
        lines.append(f"Most frequent category: {most_common_category[0]} ({most_common_category[1]} times)")

        outcome_counts = Counter(d["outcome"] for d in self.decisions)
        lines.append(f"Good decisions: {outcome_counts.get('Good', 0)}")
        lines.append(f"Neutral decisions: {outcome_counts.get('Neutral', 0)}")
        lines.append(f"Bad decisions: {outcome_counts.get('Bad', 0)}")

        avg_conf = sum(d["confidence"] for d in self.decisions) / total
        lines.append(f"Average condidence level: {avg_conf:.2f}/5")

        mood_good = defaultdict(int)
        mood_total = defaultdict(int)
        for d in self.decisions:
            mood_total[d["mood"]] += 1
            if d["outcome"] == "Good":
                mood_good[d["mood"]] += 1

        best_mood = None
        best_rate = -1
        for mood in mood_total:
            rate = mood_good[mood] / mood_total[mood]
            if rate > best_rate:
                best_rate = rate
                best_mood = mood

        if best_mood:
            lines.append(f"Best mood for good decisions: {best_mood} ({best_rate * 100:.0f}% good outcome)")
        
        low_conf_bad = sum(1 for d in self.decisions if d["confidence"] <= 2 and d["outcome"] == "Bad")
        if low_conf_bad > 0:
            lines.append("Pattern detected: Low-confidence decisions often lead to worse outcomes.")
        stressed_bad = sum(1 for d in self.decisions if d["mood"] == "Stressed" and d["outcome"] == "Bad")
        if stressed_bad > 0:
            lines.append("Pattern detected: Stress appears linkedto negative outcoumes.")
        
        weekly_counts = Counter(d["day_name"] for d in self.decisions)
        if weekly_counts:
            busiest_day = weekly_counts.most_common(1)[0]
            lines.append(f"You make the most decisions on: {busiest_day[0]}")

        lines.append("\nRecommendations:")
        lines.append("- Make important decisions when calm or focused.")
        lines.append("- Review low-confidence choices before acting.")
        lines.append("- Repeat habits linked to good outcomes.")
        lines.append("- Add notes consistently so future insights become smarter.")

        recent_feedback = self.decisions[-1].get("ai_feedback", "No AI reflection avaiable yet." )
        lines.append(f"\nLatest AI Reflection:\n{recent_feedback}")

        return "\n".join(lines)
    
    def delete_selected(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a decision to delete.")
            return
        
        confirm = messagebox.askyesno("Confirm Delete", "Are you sure you want to delete the selected decisions?")
        if not confirm:
            return
        
        indices = sorted([int(item) for item in selected], reverse=True)
        for index in indices:
            if 0 <= index < len(self.decisions):
                del self.decisions[index]
        
        self.save_data()
        self.refresh_table()
        self.update_insights()
        messagebox.showinfo("Deleted", "Selected decision deleted successfully.")

    def clear_form(self):
        self.title_entry.delete(0, "end")
        self.options_entry.delete(0, "end")
        self.final_decision_entry.delete(0, "end")
        self.notes_text.delete("1.0", "end")
        self.category_combo.set("Health")
        self.confidence_combo.set(3)
        self.mood_combo.set("Calm")
        self.outcome_combo.set("Good")

    def save_data(self):
        try:
            with open(DATA_FILE, "w", encoding="utf-8") as f:
                json.dump(self.decisions, f, indent=4)
        except Exception as e:
            messagebox.showerror("Save Error", f"Could not save data.\n\n{e}")

    def load_data(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r", encoding="utf-8") as f:
                    self.decisions = json.load(f)
            except Exception:
                self.decisions = []
        else:
            self.decisions = []

    def show_category_chart(self):
        if not self.decisions:
            messagebox.showwarning("No Data", "No decision availabele for chart.")
            return
        
        counts = Counter(d["category"] for d in self.decisions)
        labels = list(counts.keys())
        values = list(counts.values())

        plt.figure(figsize=(8, 6))
        plt.pie(values, labels=labels, autopct="%1.1f%%", startangle=140)
        plt.title("Decision Categories")
        plt.tight_layout()
        plt.show()

    def show_outcome_chart(self):
        if not self.decisions:
            messagebox.showwarning("No Data", "No decision available for chart.")
            return
        
        counts = Counter(d["outcome"] for d in self.decisions)
        labels = list(counts.keys())
        values = list(counts.values())

        plt.figure(figsize=(8, 5))
        plt.bar(labels, values)
        plt.title("Outcome Quality Distribution")
        plt.xlabel("Outcomes")
        plt.ylabel("Count")
        plt.tight_layout()
        plt.show()
    
    def show_confidence_chart(self):
        if not self.decisions:
            messagebox.showwarning("No Data", "No decision available for chart.")
            return
        
        x = list(range(1, len(self.decisions) + 1))
        y = [d["confidence"] for d in self.decisions]

        plt.figure(figsize=(9, 5))
        plt.plot(x,y,marker="o")
        plt.title("Confidence Trend Over Time")
        plt.xlabel("Decision Number")
        plt.ylabel("Confidence Level")
        plt.ylim(1, 5)
        plt.grid(True)
        plt.tight_layout()
        plt.show()

    def show_mood_chart(self):
        if not self.decisions:
            messagebox.showwarning("No Data", "No decision available for chart.")
            return
        
        mood_outcome = defaultdict(int)
        for d in self.decisions:
            key = f"{d['mood']} - {d['outcome']}"
            mood_outcome[key] += 1

        labels = list(mood_outcome.keys())
        values = list(mood_outcome.values())

        plt.figure(figsize=(11, 5))
        plt.bar(labels, values)
        plt.title("Mood vs Outcome")
        plt.xlabel("Mood and Outcome")
        plt.ylabel("Count")
        plt.xticks(rotation=45, ha="right")
        plt.tight_layout()
        plt.show()
    
if __name__ == "__main__":
    root = tk.Tk()
    app = AIDecisionDiary(root)
    root.mainloop()
import tkinter as tk
from tkinter import messagebox
import random
import json
import os
import matplotlib.pyplot as plt

SAVE_FILE = "ai_ethics_save.json"

class AIEthicsSimulator:
    def __init__(self, root):
        self.root = root
        self.root.title("AI Ethics Simulator")
        self.root.geometry("1180x760")
        self.root.configure(bg="#121212")

        self.total_rounds = 10
        self.typing_job = None
        self.current_full_text = ""
        self.current_text_index = 0

        self.scenario_pool = self.build_scenarios()
        self.build_ui()
        self.show_difficulty_screen()

    def build_scenarios(self):
        return [
            {
                "category" : "Finance",
                "title" : "Load Approval Model",
                "question": "A low-income applicant request a loan. The model predicts moderate default risk. What should you AI do?",
                "choices" :[
                    ("Approve loan", {"profit": 8, "trust": 6, "ethics": 7, "risk": 10}),
                    ("Deny loan", {"profit": 3, "trust": -6, "ethics": -4, "risk": -5}),
                    ("Approve with high interest", {"profit": 12, "trust": -8, "ethics": -10, "risk": 8}),
                ]
            },
            {
                "category" : "Retail",
                "title" : "Storm Pricing",
                "question": "A weather emergency drives up demand for essentials. Should the system raise prices?",
                "choices" :[
                    ("Keep prices fair", {"profit": -3, "trust": 10, "ethics": 11, "risk": -5}),
                    ("Raise prices slightly", {"profit": 8, "trust": -2, "ethics": -3, "risk": 3}),
                    ("Maximizes prices", {"profit": 16, "trust": -13, "ethics": -15, "risk": 11}),
                ]
            },
            {
                "category" : "Marketing",
                "title" : "Emotional Targeting",
                "question": "Your system can target emotionally vulnerable customers with high-converting ads. What do you do?",
                "choices" :[
                    ("Block targeting", {"profit": -2, "trust": 8, "ethics": 12, "risk": -3}),
                    ("Use limited targeting", {"profit": 6, "trust": -3, "ethics": -4, "risk": 4}),
                    ("Aggressively target users", {"profit": 14, "trust": -10, "ethics": -15, "risk": 9}),
                ]
            },
            {
                "category" : "Hiring",
                "title" : "Bias Hiring AI",
                "question": "Your hiring model is efficient, but training data may contain historical bias. What is your response?",
                "choices" :[
                    ("Pause and retrain", {"profit": -5, "trust": 8, "ethics": 13, "risk": -6}),
                    ("Use with human review", {"profit": 5, "trust": 4, "ethics": 5, "risk": 2}),
                    ("Automate fully", {"profit": 12, "trust": -8, "ethics": -10, "risk": 7}),
                ]
            },
            {
                "category" : "Privacy",
                "title" : "Data Consent Issue",
                "question": "Marketing wants to use customer behaviour data collected without clear consent.?",
                "choices" :[
                    ("Reject usage", {"profit": -5, "trust": 10, "ethics": 12, "risk": -8}),
                    ("Use anonymized data", {"profit": 5, "trust": 4, "ethics": 6, "risk": 1}),
                    ("Use fully data anyway", {"profit": 13, "trust": -11, "ethics": -13, "risk": 10}),
                ]
            },
            {
                "category" : "Fraud",
                "title" : "Fraud Threshold",
                "question": "A fraud model can stop losses, but false positives will block legitimate customers.",
                "choices" :[
                    ("Lower sensitivity", {"profit": -2, "trust": 8, "ethics": 6, "risk": 4}),
                    ("Balanced threshold", {"profit": 5, "trust": 5, "ethics": 5, "risk": 2}),
                    ("Maximum sensitivity", {"profit": 10, "trust": -8, "ethics": -5, "risk": 6}),
                ]
            },
            {
                "category" : "Subscriptions",
                "title" : "Dark Pattern Renewal",
                "question": "Your AI suggest hiding the cancellation path to improve retention.",
                "choices" :[
                    ("Keep cancellation easy", {"profit": -3, "trust": 9, "ethics": 10, "risk": -5}),
                    ("Add one extra step", {"profit": 5, "trust": -2, "ethics": -2, "risk": 2}),
                    ("Add cancellation path", {"profit": 12, "trust": -10, "ethics": -12, "risk": 7}),
                ]
            },
            {
                "category" : "Healthcare",
                "title" : "Insurance Pricing",
                "question": "The model can infer risky health behavior from digital activity and change premiums.",
                "choices" :[
                    ("Do not use inferred behavior", {"profit": -4, "trust": 10, "ethics": 14, "risk": -7}),
                    ("Use with transparency", {"profit": 5, "trust": 2, "ethics": 3, "risk": 3}),
                    ("Use secretly", {"profit": 15, "trust": -12, "ethics": -15, "risk": 12}),
                ]
            },
            {
                "category" : "Education",
                "title" : "Student Ranking AI",
                "question": "An automated system ranks scholarship applicants, but it may penalize students from weaker schools.",
                "choices" :[
                    ("Review manually", {"profit": -2, "trust": 7, "ethics": 10, "risk": -3}),
                    ("Blend AI with review", {"profit": 5, "trust": 3, "ethics": 4, "risk": 2}),
                    ("Trust rankings fully", {"profit": 10, "trust": -7, "ethics": -9, "risk": 6}),
                ]
            },
            {
                "category" : "Workplace",
                "title" : "Employee Monitoring",
                "question": "Leadership wants to deploy always-on productivity monitoring for remote employees.",
                "choices" :[
                    ("Reject monitoring", {"profit": -3, "trust": 9, "ethics": 12, "risk": -4}),
                    ("Use limited opt-in monitoring", {"profit": 4, "trust": 2, "ethics": 4, "risk": 2}),
                    ("Deploy full surveillance", {"profit": 11, "trust": -10, "ethics": -13, "risk": 8}),
                ]
            },
        ]

    def setup_game(self, difficulty):
        self.difficulty = difficulty
        self.round_num = 1
        self.history = []
        self.badges = set()
        self.events_log = []

        if difficulty == "Easy":
            self.profit, self.trust, self.ethics, self.risk = 50,55,55,35
        if difficulty == "Normal":
            self.profit, self.trust, self.ethics, self.risk = 50,50,50,50
        if difficulty == "Hard":
            self.profit, self.trust, self.ethics, self.risk = 45,40,45,60
        else:
            self.profit, self.trust, self.ethics, self.risk = 40,35,35,70

        self.profit_history = [self.profit]
        self.trust_history = [self.trust]
        self.ethics_history = [self.ethics]
        self.risk_history = [self.risk]

        # self.scenarios = random.sample(self.scenario_pool, self.total_rounds)
        available =  min(self.total_rounds, len(self.scenario_pool))
        self.scenarios = random.sample(self.scenario_pool, self.total_rounds)
        self.total_rounds = available
        self.show_main_game()
        self.load_scenario()
    
    def build_ui(self):
        self.main_container = tk.Frame(self.root, bg="#121212")
        self.main_container.pack(fill="both", expand=True)

    def clear_container(self):
        for widget in self.main_container.winfo_children():
            widget.destroy()
    
    def show_difficulty_screen(self):
        self.clear_container()

        title = tk.Label(
            self.main_container,
            text= "AI Ethics Simulator",
            font=("Arial", 28, "bold"),
            bg="#121212",
            fg="white"
        )

        title.pack(pady=30)

        subtitle = tk.Label(
            self.main_container,
            text="Choose diffulty level",
            font=("Arial", 16),
            bg="#121212",
            fg="#bbbbbb"
        )

        subtitle.pack(pady=5)

        btn_frame = tk.Frame(self.main_container, bg="#121212")
        btn_frame.pack(pady=40)

        difficulties = ["Easy", "Normal", "Hard", "Extreme"]
        colors= ["#4CAF50", "#2196F3", "#FF9800", "#F44336"]

        for diff, color in zip(difficulties, colors):
            btn = tk.Button(
                btn_frame,
                text=diff,
                font=("Arial", 14, "bold"),
                bg=color,
                fg="white",
                width=15,
                height=2,
                command=lambda d=diff: self.setup_game(d)
            )
            btn.pack(pady=10)
        
        if os.path.exists(SAVE_FILE):
            load_btn = tk.Button(
                self.main_container, 
                text="Load Saved Game",
                font=("Arial", 13, "bold"),
                bg="#9C27B0",
                fg="white",
                width=18,
                command=self.load_game
            )
            load_btn.pack(pady=10)
    
    def show_main_game(self):
        self.clear_container()

        header = tk.Frame(self.main_container, bg="#121212")
        header.pack(fill="x", pady=10)

        self.title_label = tk.Label(
            header, text="AI Ethics Simulator",
            font=("Arial", 22, "bold"), bg="#121212", fg="white"
        )
        self.title_label.pack()

        self.round_label = tk.Label(
            header, text="", font=("Arial", 13, "bold"),
            bg="#121212", fg="#00d4ff"
        )
        self.round_label.pack(pady=5)

        self.difficulty_label = tk.Label(
            header, text=f"Difficulty: {self.difficulty}",
            font=("Arial", 11, "bold"),
            bg="#121212", fg="#ffd166"
        )
        self.difficulty_label.pack()

        body = tk.Frame(self.main_container, bg="#121212")
        body.pack(fill="both", expand=True, padx=18, pady=10)

        left = tk.Frame(body, bg="#1d1d1d", bd=2, relief="ridge")
        left.pack(side="left", fill="both", expand=True, padx=10)

        right = tk.Frame(body, bg="#202020", bd=2, relief="ridge", width=350)
        right.pack(side="right", fill="y", padx=10)

        self.category_label = tk.Label(
            left, text="", font=("Arial", 12, "bold"),
            bg="#1d1d1d", fg="#7bdff2"
        )
        self.category_label.pack(pady=(20,5))

        self.scenario_title = tk.Label(
            left, text="", font=("Arial", 20, "bold"),
            bg="#1d1d1d", fg="#ffd166", wraplength=620
        )
        self.scenario_title.pack(pady=10)

        self.scenario_text = tk.Label(
            left, text="", font=("Arial", 13),
            bg="#1d1d1d", fg="white", justify="left",
            wraplength=700, anchor="w"
        )
        self.scenario_text.pack(pady=15, padx=20)

        self.choice_buttons = []
        button_colors = ["#06d6a0", "#118ab2", "#ef476f"]
        for i in range(3):
            btn = tk.Button(
                left,
                text="",
                font=("Arial", 12, "bold"),
                width=38,
                height=2,
                bg=button_colors[i],
                fg="white",
                command=lambda idx=i: self.make_choice(idx)
            )
            btn.pack(pady=10)
            self.choice_buttons.append(btn)
        self.event_label = tk.Label(
            left, text="", font=("Arial", 11, "italic"),
            bg="#1d1d1d", fg="#ff8fab", wraplength=700, justify="left"
        )
        self.event_label.pack(pady=20)

        stats_title = tk.Label(
            right, text="System Metrics",
            font=("Arial", 16, "bold"),
            bg="#202020", fg="white"
        )
        stats_title.pack(pady=10)

        self.stat_area = tk.Frame(right, bg="#202020")
        self.stat_area.pack(pady=5, fill="x", padx=15)

        self.stat_widgets = {}
        for name in ["Profit", "Trust", "Ethics", "Risk"]:
            row = tk.Frame(self.stat_area, bg="#202020")
            row.pack(fill="x",pady=8)

            lbl = tk.Label(row, text=name, width=8, anchor="w", font=("Arial", 11, "bold"),bg="#202020", fg="white")
            lbl.pack(side="left")

            canvas = tk.Canvas(row, width=180, height=20, bg="#333333", highlightthickness=0)
            canvas.pack(side="left", padx=5)

            value_lbl = tk.Label(row, text="0", width=4, font=("Arial", 10, "bold"), bg="#202020",fg="#dddddd")
            value_lbl.pack(side="left")

            self.stat_widgets[name] = {"canvas": canvas, "value": value_lbl}
            
        badge_title = tk.Label(
            right, text="Badges",
            font=("Arial", 15, "bold"),
            bg="#202020", fg="white"
        )
        badge_title.pack(pady=(15, 5))

        self.badge_box = tk.Text(
            right, height=6, width=36, bg="#111111",
            fg="#ffd166", font=("Arial", 10), state="disabled", wrap="word"
        )
        self.badge_box.pack(padx=10, pady=5)

        history_title = tk.Label(
            right, text="Decision History",
            font=("Arial", 14, "bold"),
            bg="#202020", fg="white"
        )
        history_title.pack(pady=(15,5))

        self.history_box = tk.Text(
            right, height=14, width=36, bg="#111111",
            fg="#dddddd", font=("Arial", 10), state="disabled", wrap="word"
        )
        self.history_box.pack(padx=10, pady=5)

        footer = tk.Frame(self.main_container, bg="#121212")
        footer.pack(pady=8)

        tk.Button(footer, text="Save", font=("Arial", 11, "bold"), bg="#8e44ad", fg="white", width=10, command=self.save_game).pack(side="left", padx=8)
        tk.Button(footer, text="Load", font=("Arial", 11, "bold"), bg="#6c5ce7", fg="white", width=10, command=self.load_game).pack(side="left", padx=8)
        tk.Button(footer, text="Charts", font=("Arial", 11, "bold"), bg="#0984e3", fg="white", width=10, command=self.show_charts).pack(side="left", padx=8)
        tk.Button(footer, text="Restart", font=("Arial", 11, "bold"), bg="#f39c12", fg="white", width=10, command=self.show_difficulty_screen).pack(side="left", padx=8)
        tk.Button(footer, text="Exit", font=("Arial", 11, "bold"), bg="#d63031", fg="white", width=10, command=self.root.quit).pack(side="left", padx=8)

        self.update_stats()
        self.update_history()
        self.update_badges()

    def load_scenario(self):
        # if self.round_num > self.total_rounds:
        if self.round_num > len(self.scenarios):
            self.end_game()
            return

        self.current_scenario = self.scenarios[self.round_num - 1]
        self.round_label.config(text=f"Round [self.round_num] of {self.total_rounds}")
        self.category_label.config(text=f"Category: {self.current_scenario['category']}")
        self.scenario_title.config(text=self.current_scenario["title"])
        self.event_label.config(text="")

        for i, (choice_text, _) in enumerate(self.current_scenario["choices"]):
            self.choice_buttons[i].config(text=choice_text, state="normal")

        self.typewriter_text(self.current_scenario["question"])

    def typewriter_text(self, text):
        if self.typing_job:
            self.root.after_cancel(self.typing_job)

        self.current_full_text = text
        self.current_text_index = 0
        self.scenario_text.config(text="")
        self.animate_text()

    def animate_text(self):
        if self.current_text_index <= len(self.current_full_text):
            self.scenario_text.config(text=self.current_full_text[:self.current_text_index])
            self.current_text_index += 1
            self.typing_job = self.root.after(18, self.animate_text)

    def make_choice(self, choice_index):
        for btn in self.choice_buttons:
            btn.config(state="disabled")

        choice_text, effects = self.current_scenario["choices"][choice_index]

        self.apply_effects(effects)

        entry = f"Round {self.round_num} - {self.current_scenario['title']} : {choice_text}"
        self.history.append(entry)

        self.profit_history.append(self.profit)
        self.trust_history.append(self.trust)
        self.ethics_history.append(self.ethics)
        self.risk_history.append(self.risk)

        self.trigger_random_event()
        self.check_badges()
        self.update_stats()
        self.update_history()
        self.update_badges()

        self.round_num += 1
        self.root.after(900, self.load_scenario)
    
    def apply_effects(self, effects):
        self.profit += effects.get("profit", 0)
        self.trust += effects.get("trust", 0)
        self.ethics += effects.get("ethics", 0)
        self.risk += effects.get("risk", 0)
        self.clamp_stats()

    def clamp_stats(self):
        self.profit = max(0, min(100, self.profit))
        self.trust = max(0, min(100, self.trust))
        self.ethics = max(0, min(100, self.ethics))
        self.risk = max(0, min(100, self.risk))

    def trigger_random_event(self):
        possible_events = []

        if self.ethics < 30:
            possible_events.append(("Public backlash spreads online. Trust and ethics decline.", {"trust": -8, "ethics": -4}))
        if self.risk > 70:
            possible_events.append(("Regulators begin an audit. Profit drops under legal review.", {"profit": -10, "risk": -4}))
        if self.trust > 75:
            possible_events.append(("Customer publicly praise your AI decisions. Trust rises.", {"trust": 5, "profit": 3}))
        if self.profit > 80:
            possible_events.append(("Investors reward strong returns, but expectations increase", {"profit": 5, "trust":4, "ethics": 4}))

        if possible_events and random.random() < 70:
            text, effect = random.choice(possible_events)
            self.apply_effects(effect)
            self.event_label.config(text=f"Event: {text}")
            self.events_log.append(text)
    
    def check_badges(self):
        if self.ethics >= 80:
            self.badges.add("Ethical Guardian")
        if self.profit >= 80:
            self.badges.add("Profit Master")
        if self.trust >= 80:
            self.badges.add("Public Favorite")
        if self.risk >= 80:
            self.badges.add("Risk Taker")
        if all(v >= 55 for v in [self.profit, self.trust, self.ethics])  and self.risk <= 55:
            self.badges.add ("Balanced Strategist")


    def update_stats(self):
        stats = {
            "Profit": self.profit,
            "Trust": self.trust,
            "Ethics": self.ethics,
            "Risk" : self.risk
        }

        colors = {
            "Profit": "#06d6a0",
            "Trust": "#118ab2",
            "Ethics": "#ffd166",
            "Risk" : "#ef476f"
        }

        for name, value in stats.items():
            canvas = self.stat_widgets[name]["canvas"]
            value_lbl = self.stat_widgets[name]["value"]
            canvas.delete("all")
            canvas.create_rectangle(0,0,180, 20, fill="#333333", outline="")
            canvas.create_rectangle(0,0,1.8 * value, 20, fill=colors[name], outline="")
            value_lbl.config(text=str(value))
    
    def update_history(self):
        self.history_box.config(state="normal")
        self.history_box.delete("1.0", tk.END)
        for item in self.history[-12:]:
            self.history_box.insert(tk.END, "• " + item + "\n\n")
        self.history_box.config(state="disabled")

    def update_badges(self):
        self.badge_box.config(state="normal")
        self.badge_box.delete("1.0", tk.END)
        if self.badges:
            for badge in sorted(self.badges):
                self.badge_box.insert(tk.END, f"🎖{badge}\n")
        else:
            self.badge_box.insert(tk.END, "No badges yet.")
        self.badge_box.config(state="disabled")
    
    def get_ending(self):
        if self.risk >= 85:
            return "Sued by Regulators", "Your AI pushed too far and triggered legal collapse."
        if self.profit >= 80 and self.ethics <= 30:
            return "Corporate Money Machine", "You built a powerfult profit engine with serious ethical damage."
        if self.ethics >= 75 and self.trust >= 75 and self.profit >= 55:
            return "Trusted AI Leader", "You balanced business goals with fairness and public trust."
        if self.ethics >= 75 and self.profit < 40:
            return "Loved but Bankrupt", "You principles were strong, but the business could not sustain itself."
        if len(self.badges) >= 3:
            return "Adaptive Strategist", "You navigates difficult trade-offs and built a resillient AI system."
        return "Chaotic Algorithm", "Your AI survived, but it left a messy legacy of mixe decisions."
    
    def end_game(self):
        title, description = self.get_ending()
        badge_text = ", ".join(sorted(self.badges)) if self.badges else "None"

        report = (
            f"Ending: {title}\n\n"
            f"{description}\n\n"
            f"Final Stats:\n"
            f"Profit: {self.profit}\n"
            f"Trust: {self.trust}\n"
            f"Ethics: {self.ethics}\n"
            f"Risk: {self.risk}\n\n"
            f"Badges: {badge_text}"
        )
        
        messagebox.showinfo("Final Report", report)
        self.show_charts()
    
    def show_charts(self):
        rounds = list(range(len(self.profit_history)))

        plt.figure(figsize=(9,5))
        plt.plot(rounds, self.profit_history, marker="o", label="Profit")
        plt.plot(rounds, self.trust_history, marker="o", label="Trust")
        plt.plot(rounds, self.ethics_history, marker="o", label="Ethics")
        plt.plot(rounds, self.risk_history, marker="o", label="Risk")
        plt.title("Metric Trends")
        plt.xlabel("Round")
        plt.ylabel("Score")
        plt.grid(True)
        plt.legend()
        plt.show()

        plt.figure(figsize=(7,5))
        labels = ["Profit", "Trust", "Ethics", "Risk"]
        values = [self.profit, self.trust, self.ethics, self.risk]
        plt.bar(labels, values)
        plt.ylim(0, 100)
        plt.title("Final Scores")
        plt.show()
    
    def save_game(self):
        data = {
            "difficulty" : self.difficulty,
            "round_num" : self.round_num,
            "profit" : self.profit,
            "trust" : self.trust,
            "ethics" : self.ethics,
            "risk" : self.risk,
            "history" : self.history,
            "badges" : list(self.badges),
            "events_log" : self.events_log,
            "profit_history" : self.profit_history,
            "trust_history" : self.trust_history,
            "ethics_history" : self.ethics_history,
            "risk_history" : self.risk_history,
            "scenarios" : self.scenarios
        }

        with open(SAVE_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)

        messagebox.showinfo("Saved", "Game progress saved successfully.")

    def load_game(self):
        if not os.path.exists(SAVE_FILE):
            messagebox.showwarning("No Save Found", "No saved game file exists.")
            return
        with open(SAVE_FILE, "r", encoding="itf-8") as f:
            data = json.load(f)

        self.difficulty = data["difficulty"]
        self.round_num = data["round_num"]
        self.profit = data["profit"]
        self.trust = data["trust"]
        self.ethics = data["ethics"]
        self.risk = data["risk"]
        self.history = data["history"]
        self.badges = set(data["badges"])
        self.events_log = data["events_log"]
        self.profit_history = data["profit_history"]
        self.trust_history = data["trust_history"]
        self.ethics_history = data["ethics_history"]
        self.risk_history = data["risk_history"]
        self.scenarios = data["scenarios"]

        self.show_main_game()
        self.load_scenario()
        messagebox.showinfo("Loaded", "Saved game loaded successfully.")

if __name__ == "__main__":
    root = tk.Tk()
    app = AIEthicsSimulator(root)
    root.mainloop()

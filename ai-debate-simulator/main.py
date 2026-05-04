import tkinter as tk
from tkinter import messagebox, scrolledtext
import random
from datetime import datetime

class AIDebateSimulator:
    def __init__(self, root):
        self.root = root
        self.root.title("AI Debate Simulator")
        self.root.geometry("900x700")
        self.root.configure(bg="#f4f6f8")

    
        self.pro_argument_master = [
            "AI Increases efficiency and productivity.",
            "AI reduces human error in critical systems."
            "AI creates new job opportunities.",
            "AI helps business make faster decisions.",
            "AI can handle repetitive tasks better than humans.",
            "AI improves customer sevice through automation.",
            "AI supports innovation across industries."
        ]

        self.con_arguments_master = [
            "AI can replace jobs and cause unemployment.",
            "AI lacks human empathy and judgment.",
            "AI systems can be biased and unfair.",
            "AI may increase dependece on technology.",
            "AI can create privacy and security risks.",
            "AI decisions can be difficult to explain.",
            "AI may widen inequality if access is limited."
        ]

        self.reset_game_data()
        self.build_ui()
    
    def reset_game_data(self):
        self.topic = "" 
        self.round_number = 0
        self.max_rounds = 3
        self.scores = {"Pro":0, "Con": 0}
        self.used_pro = set()
        self.used_con = set()
        self.rounds_data = []
        self.current_pro = "" 
        self.current_con = ""
    
    def build_ui(self):
        title = tk.Label(
            self.root, 
            text="AI Debate Simulator",
            font=("Arial", 20, "bold"),
            bg="#f4f6f8",
            fg="#1f2d3d"
        )

        title.pack(pady=10)

        topic_frame = tk.Frame(self.root, bg="#f4f6f8")
        topic_frame.pack(pady=5)

        tk.Label(
            topic_frame,
            text="Debate Topic:",
            font=("Arial", 12, "bold"),
            bg="#f4f6f8"
        ).pack(side="left", padx=5)

        self.topic_entry = tk.Entry(topic_frame, width=50, font=("Arial", 12))
        self.topic_entry.pack(side="left", padx=5)

        self.start_button = tk.Button(
            topic_frame,
            text="Start Debate",
            font=("Arial", 11, "bold"),
            bg="#4caf50",
            fg="white",
            command=self.start_debate
        )

        self.start_button.pack(side="left", padx=5)
        scoreboard_frame = tk.Frame(self.root, bg="#f4f6f8")
        scoreboard_frame.pack(pady=10)

        self.round_label = tk.Label(
            scoreboard_frame,
            text="Round: 0 / 3",
            font=("Arial", 12, "bold"),
            bg="#f4f6f8",
            fg="#333"
        )
        self.round_label.grid(row=0, column=0, padx=20)

        self.pro_score_label = tk.Label(
            scoreboard_frame,
            text="Pro: 0",
            font=("Arial", 12, "bold"),
            bg="#d4edda",
            fg="#155724",
            width=12
        )
        self.pro_score_label.grid(row=0, column=1, padx=10)

        self.con_score_label = tk.Label(
            scoreboard_frame,
            text="Con: 0",
            font=("Arial", 12, "bold"),
            bg="#f8d7da",
            fg="#721c24",
            width=12
        )
        self.con_score_label.grid(row=0, column=2, padx=10)

        debate_frame = tk.Frame(self.root, bg="#f4f6f8")
        debate_frame.pack(pady=10, fill="x", padx=20)

        self.pro_label = tk.Label(
            debate_frame,
            text="🟢 Pro Argument will appear here.",
            font=("Arial", 12),
            bg="#d4edda",
            fg="#155724",
            wraplength=350,
            justify="left",
            anchor="w",
            padx=10,
            pady=10,
            relief="groove",
            width=40,
            height=5
        )
        self.pro_label.grid(row=0, column=0, padx=10, sticky="nsew")

        self.con_label = tk.Label(
            debate_frame,
            text="🔴 Con Argument will appear here.",
            font=("Arial", 12),
            bg="#f8d7da",
            fg="#721c24",
            wraplength=350,
            justify="left",
            anchor="w",
            padx=10,
            pady=10,
            relief="groove",
            width=40,
            height=5
        )
        self.con_label.grid(row=0, column=1, padx=10, sticky="nsew")

        user_arg_frame = tk.Frame(self.root, bg="#f4f6f8")
        user_arg_frame.pack(pady=10)

        tk.Label(
            user_arg_frame,
            text="Your Argument:",
            font=("Arial", 12, "bold"),
            bg="#f4f6f8"
        ).pack(anchor="w")

        self.user_argument_entry = tk.Entry(user_arg_frame, width=80, font=("Arial", 11))
        self.user_argument_entry.pack(pady=5)

        button_frame = tk.Frame(self.root, bg="#f4f6f8")
        button_frame.pack(pady=10)

        self.pro_win_button = tk.Button(
            button_frame,
            text="Pro Wins Round",
            font=("Arial", 11, "bold"),
            bg="#28a745",
            fg="white",
            width=18,
            command=lambda: self.record_round_winner("Pro"),
            state="disabled"
        )
        self.pro_win_button.grid(row=0, column=0, padx=10)

        self.con_win_button = tk.Button(
            button_frame,
            text="Con Wins Round",
            font=("Arial", 11, "bold"),
            bg="#dc3545",
            fg="white",
            width=18,
            command=lambda: self.record_round_winner("Con"),
            state="disabled"
        )
        self.con_win_button.grid(row=0, column=1, padx=10)

        self.next_round_button = tk.Button(
            button_frame,
            text="Next Round",
            font=("Arial", 11, "bold"),
            bg="#007bff",
            fg="white",
            width=18,
            command= self.next_round,
            state="disabled"
        )
        self.next_round_button.grid(row=0, column=2, padx=10)

        history_label = tk.Label(
            self.root,
            text="Debate History",
            font=("Arial", 13, "bold"),
            bg="#f4f6f8",
            fg="#12fd3d"
        )
        history_label.pack(pady=(15,5))

        self.history_box =scrolledtext.ScrolledText(
            self.root,
            width=100,
            height=16, 
            font=("Courier New", 10),
            wrap=tk.WORD
        )

        self.history_box.pack(padx=20, pady=5)
        self.history_box.config(state="disabled")

        reset_frame = tk.Frame(self.root, bg="#f4f6f8")
        reset_frame.pack(pady=10)

        self.reset_button = tk.Button(
            reset_frame,
            text="Reset Debate",
            font=("Arial", 11, "bold"),
            bg="#6c757d",
            fg="white",
            width=18,
            command=self.reset_ui
        )
        self.reset_button.pack()

    def start_debate(self):
        topic = self.topic_entry.get().strip()
        if not topic:
            messagebox.showwarning("Missing Topic", "Please enter a debate topic.")
            return
        
        self.reset_game_data()
        self.topic = topic
        self.append_history(f"=== Debate Started ===")
        self.append_history(f"Topic: {self.topic}\n")

        self.start_button.config(state="disabled")
        self.topic_entry.config(state="disabled")
        self.next_round()

    def get_unique_argument(self, argument_list, used_set):
        available = [arg for arg in argument_list if arg not in used_set]
        if not available:
            chosen = random.choice(argument_list)
        else:
            chosen = random.choice(available)
            used_set.add(chosen)
        return chosen

    def next_round(self):
        if self.round_number >= self.max_rounds:
            self.finish_debate()
            return
        
        self.round_number += 1
        self.round_label.config(text=f"Round: {self.round_number} / {self.max_rounds}")

        self.current_pro = self.get_unique_argument(self.pro_argument_master, self.used_pro)
        self.current_con = self.get_unique_argument(self.con_arguments_master, self.used_con)
        
        if "ai" in self.topic.lower():
            self.current_pro = self.current_pro + "It also reflects the growing role of AI in modern society."
            self.current_con = self.current_con + "This is especially important in debates about AI ethics and control."

            self.pro_label.config(text=f"🟢 Pro:\n {self.current_pro}")
            self.con_label.config(text=f"🔴 Con:\n {self.current_con}")

            self.user_argument_entry.delete(0, tk.END)

            self.pro_win_button.config(state="normal")
            self.con_win_button.config(state="normal")
            self.next_round_button.config(state="disabled")

            self.append_history(f"--- Round {self.round_number}---")
            self.append_history(f"Pro: {self.current_pro}")
            self.append_history(f"Con: {self.current_con}")

    def record_round_winner(self, winner):
        user_argument =self.user_argument_entry.get().strip()

        if user_argument:
            self.append_history(f"Winner: {winner}\n")

        self.scores[winner] += 1
        self.update_scoreboard()

        self.rounds_data.append({
            "round" : self.round_number,
            "pro": self.current_pro,
            "con": self.current_con,
            "user_argument": user_argument,
            "winner": winner
        })

        self.pro_win_button.config(state="disabled")
        self.con_win_button.config(state="disabled")

        if self.round_number < self.max_rounds:
            self.next_round_button.config(state="normal")
        else:
            self.finish_debate()
            
    def update_scoreboard(self):
        self.pro_score_label.config(text=f"Pro: {self.scores['Pro']}")
        self.con_score_label.config(text=f"Con: {self.scores['Con']}")

    def finish_debate(self):
        self.pro_win_button.config(state="disabled")
        self.con_win_button.config(state="disabled")
        self.next_round_button.config(state="disabled")

        if self.scores["Pro"] > self.scores["Con"]:
            final_winner = "Pro"
        elif self.scores["Con"] > self.score["Pro"]:
            final_winner = "Con"
        else:
            final_winner = "Tie"

        self.append_history("=== Debate Finished ===")
        self.append_history(f"Final Score -> Pro:{self.scores['Pro']} | Con: {self.scores['Con']}")
        self.append_history(f"Final Winner: {final_winner}\n")

        self.save_debate(final_winner)

        messagebox.showinfo(
            "Debate Finished",
            f"Final Score\nPro: {self.scores['Pro']}\nCon: {self.scores['Con']}\n\nWinner: {final_winner}"
        )

    def save_debate(self, final_winner):
        with open("debate_log.txt", "a", encoding="utf-8") as file:
            file.write("=" *60 + "\n")
            file.write(f"Date: {datetime.now()}\n")
            file.write(f"Topic: {self.topic}\n\n")


            for data in self.rounds_data:
                file.write(f"Round {data['round']}\n")
                file.write(f"Pro: {data['pro']}\n")
                file.write(f"Con: {data['con']}\n")
                if data["user_argument"]:
                    file.write(f"User Argument: {data['user_argument']}\n")
                file.write(f"Winner: {data['winner']}\n")
                file.write(f"-" *30 + "\n") 
            
            file.write(f"Final Score - Pro: {self.scores['Pro']} | Con: {self.scores['Con']}\n")
            file.write(f"Final Winner: {final_winner}\n")
            file.write("=" * 60 + "\n\n")

    def append_history(self, text):
        self.history_box.config(state="normal")
        self.history_box.insert(tk.END, text + "\n")
        self.history_box.see(tk.END)
        self.history_box.config(state="disabled")

    def reset_ui(self):
        self.reset_game_data()
        self.topic_entry.config(state="normal")
        self.topic_entry.delete(0, tk.END)
        self.start_button.config(state="normal")

        self.round_label.config(text="Round: 0 / 3")
        self.pro_score_label.config(text="Pro: 0")
        self.con_score_label.config(text="Con: 0")
    
        self.pro_label.config(text=f"🟢 Pro Argument will appear here.")
        self.con_label.config(text=f"🔴 Con Argument will appear here.")
        self.user_argument_entry.delete(0, tk.END)

        self.pro_win_button.config(state="disabled")
        self.con_win_button.config(state="disabled")
        self.next_round_button.config(state="disabled")

        self.history_box.config(state="normal")
        self.history_box.delete("1.0", tk.END)
        self.history_box.config(state="disabled")
    
if __name__ == "__main__":
    root = tk.Tk()
    app = AIDebateSimulator(root)
    root.mainloop()
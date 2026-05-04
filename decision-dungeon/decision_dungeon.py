import tkinter as tk
from tkinter import ttk
import random
from dataclasses import dataclass
from typing import Dict, List, Tuple, Optional

@dataclass
class Event:
    text: str
    choices: List[Tuple[str, Dict[str, int]]]
    tag: str #"safe", "neutral", "danger"

class DecisionDungeon:
    MAX_STAT = 120
    MIN_STAT = 0
    WIN_ROUNDS =12 

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("🏰 Decision Dungeon")
        self.root.geometry("700x590")
        self.root.minsize(700, 590)

        self._build_events()
        self._reset_game()
        self._build_ui()
        self._render()
        self.next_event()

    #--------------------
    # Game Setup
    #--------------------

    def _reset_game(self):
        self.money = 100
        self.health = 100
        self.energy = 100
        self.reputation = 100
        self.round = 0
        self.game_over = False

        #Inventory
        self.potions = 1
        self.shields = 0
        self.keys = 0

        self.last_choice_idx: Optional[int] = None
        self.same_choice_streak = 0

    def _build_events(self):
        self.events: List[Event] = [
            Event(
                text="You spot a small abandoned cart on the road.",
                choices=[
                    ("Search it", {"energy": -6, "money": +10, "potion": +1}),
                    ("Leave it alone", {"reputation": +4}),
                    ("Set camp nearby", {"health": +6, "energy": +6}),
                ],
                tag="safe",
            ),
            Event(
                text="A monster attacks your camp at night!",
                choices=[
                    ("Fight bravely", {"health": -22, "reputation": +15, "shield": +1}),
                    ("Run away", {"energy": -18, "reputation": -10}),
                    ("Hide quitely", {"energy": -8, "reputation": -3}),
                ],
                tag="danger",
            ),
            Event(
                text="A traveling healer offers you a potion for  coins.",
                choices=[
                    ("Buy potion (-15 money)", {"money": -15, "potion": +1}),
                    ("Ask for charity", {"reputation": +6, "energy": -6}),
                    ("Decline", { "reputation": -3}),
                ],
                tag="neutral",
            ),
            Event(
                text="Bandits deman a toll at the bridge.",
                choices=[
                    ("Pay (-18  money)", {"money": -18}),
                    ("Fight them", {"health": -25, "reputation": +12, "money" : +10}),
                    ("Sneak around", {"energy": -16, "key": +1}),
                ],
                tag="danger",
            ),
            Event(
                text="A villager aks for help repairing their home.",
                choices=[
                    ("Help for free", {"energy": -10, "reputation": +18}),
                    ("Help for payment", {"energy": -10, "money": +15, "reputation": +6}),
                    ("Refuse", {"reputation": -12}),
                ],
                tag="safe",
            ),
            Event(
                text="You found a locked chest half-buried in the mud. (Require key)",
                choices=[
                    ("Open chest (Requires Key)", {"key_required": 1, "money": +35, "potion": +1, "reputation": +8}),
                    ("Force it open", {"health": -18, "energy": -10, "money": +15}),
                    ("Leave it", { "reputation": +2}),
                ],
                tag="neutral",
            ),
            Event(
                text="A rival spreads rumors about you in the kingdom.",
                choices=[
                    ("Confront publicly", {"energy": -10, "reputation": +12, "health": -6}),
                    ("Respond calmly", {"reputation": +8, "energy": -4}),
                    ("Ignore", { "reputation": -14}),
                ],
                tag="neutral",
            ),
            Event(
                text="Supplies are running low.",
                choices=[
                    ("Buy supplies (-20 money)", {"money": -20, "health": +10, "energy":+10 }),
                    ("Rations supplies", {"health": -8, "energy": -6, "money" : +5}),
                    ("Hunt for food", {"energy": -12, "health": +14}),
                ],
                tag="danger",
            ),
        ]

    #--------------------
    # Difficulty + selection
    #--------------------

    def difficulty_multiplier(self) -> float:
        return 1.0 + (self.round * 0.05)
    
    def event_weights(self) -> Dict[str, int]:
        if self.round <= 3:
            return {"safe":5, "neutral": 4, "danger": 2}
        elif self.round <= 7:
            return {"safe": 3, "neutral": 4, "danger": 4}
        else:
            return {"safe": 2, "neutral": 3, "danger": 6}
        
    def pick_event(self) -> Event:
        weights = self.event_weights()
        w = [weights.get(e.tag, 1) for e in self.events]
        return random.choices(self.events, weights=w, k=1)[0]
    
    #--------------------
    # UI
    #--------------------
    def _build_ui(self):
        outer = ttk.Frame(self.root, padding=12)
        outer.pack(fill="both", expand=True)

        header = ttk.Frame(outer)
        header.pack(fill="x")

        ttk.Label(header, text="🏰 Decision Dungeon", font=("Arial", 16, "bold")).pack(side="left")
        self.round_lbl = ttk.Label(header, text="", font=("Arial", 11))
        self.round_lbl.pack(side="right")

        top_row = ttk.Frame(outer)
        top_row.pack(fill="x", pady=10)

        stats = ttk.LabelFrame(top_row, text="Stats", padding=10)
        stats.pack(side="left", fill="both", expand=True, padx=(0,8))

        self.bars = {}
        for name in ["money", "health", "energy", "reputation"]:
            row = ttk.Frame(stats)
            row.pack(fill="x", pady=3)
            ttk.Label(row, text=name.title(), width=12).pack(side="left")
            bar = ttk.Progressbar(row, maximum=self.MAX_STAT)
            bar.pack(side="left", fill="x", expand=True, padx=8)
            val = ttk.Label(row, text="0", width=4)
            bar.pack(side="right")
            self.bars[name] = (bar, val)

        inv = ttk.LabelFrame(top_row, text="Invenrory", padding=10)
        stats.pack(side="right", fill="y")
        
        self.inv_var = tk.StringVar()
        self.inv_lbl = ttk.Label(inv, textvariable=self.inv_var, justify="left")
        self.inv_lbl.pack(anchor="w", pady=(0,8))

        self.use_potion_btn = ttk.Button(inv, text="🧪 Use Potion (+25 Health)", command=self.use_potion)
        self.use_potion_btn.pack(fill="x", pady=2)

        self.status_var = tk.StringVar(value="Ready.")
        ttk.Label(outer, textvariable=self.status_var).pack(anchor="w", pady=(2,8))

        event_box =  ttk.Label(outer, text="Scenario", padding=10)
        event_box.pack(fill="x", pady=6)

        self.event_text = tk.StringVar()
        ttk.Label(event_box, textvariable=self.event_text, wraplength=650, font=("Arial", 12)).pack(fill="x")

        self.choice_btns = []
        for _ in range(3):
            b = ttk.Button(outer, text="Choice")
            b.pack(fill="x", pady=4)
            self.choice_btns.append(b)

        log_box = ttk.LabelFrame(outer, text="Game Log", padding=10)
        log_box.pack(fill="both", expand=True, pady=8)

        self.log = tk.Text(log_box, height=10, wrap="word")
        self.log.pack(fill="both", expand=True)
        self.log.config(state="disabled")

        bottom = ttk.Frame(outer)
        bottom.pack(fill="x", pady=6)

        ttk.Button(bottom, text="Restart", command=self.restart).pack(side="right")
    
    #--------------------
    # Helpers
    #--------------------
    def _clamp(self, v: int) -> int:
        return max(self.MIN_STAT, min(self.MAX_STAT, v))

    def _log(self, msg: str):
        self.log.config(state="normal")
        self.log.insert("end", msg + "\n")
        self.log.see("end")
        self.log.config(state="disabled")

    def _render(self):
        self.round_lbl.config(text=f"Round: {self.round}/{self.WIN_ROUNDS}")

        for name in ["money", "health", "energy", "reputation"]:
            bar, val = self.bars[name]
            current = getattr(self, name)
            bar["value"] = current
            val.config(text=str(current))

        self.inv_var.set(
            f"🧪Potion: {self.potions}\n"
            f"🛡 Shield: {self.shields}\n"
            f"🗝 Gold key: {self.keys}\n"
        )
        self.use_potion_btn.config(state=("normal" if self.potions > 0 and not self.game_over else "disabled"))

    def _disabled_choices(self):
        for b in self.choice_btns:
            b.config(state="disabled")

    def _enable_choices(self):
        for b in self.choice_btns:
            b.config(state="normal")

    #--------------------
    # Inventory Actions
    #--------------------

    def use_potion(self):
        if self.game_over or self.potions <= 0:
            return
        self.potions -=1
        self.health = self._clamp(self.health + 25)
        self.status_var.set("🧪Potion used! +25 Health.")
        self._log("Used Potion -> health:+25")
        self._render()

    def _apply_inventory_delta(self, key: str, delta: int):
        if key == "potion":
            self.potions = max(0, self.potions +  delta)
        elif key == "shield":
            self.shields  = max(0, self.shields +  delta)
        elif key == "key":
            self.shields  = max(0, self.keys +  delta)

    #--------------------
    # Core game loop
    #--------------------
    def next_event(self):
        if self.game_over:
            return
        
        if self.round >= self.WIN_ROUNDS:
            self.status_var.set("🎉You survived all rounds! You win!")
            self._log("WIN: Survived the dungeon.")
            self.game_over = True
            self._disabled_choices()
            self._render()
            return
        
        self.round += 1
        self.current_events = self.pick_event()
        self.event_text.set(self.current_events.text)

        for idx, (label, eff) in enumerate(self.current_events.choices):
            self.choice_btns[idx].config(
                text=label,
                command=lambda i=idx, t=label, e=eff: self._apply_choice(i, t, e)
            )
        self.status_var.set(f"Difficulty x{self.difficulty_multiplier():.2f} - Choose wisely")
        self._render()

    def _apply_choice(self, choice_idx:int, choice_label:str, effect: Dict[str, int]):
        if self.game_over:
            return
        
        if self.last_choice_idx == choice_idx:
            self.same_choice_streak += 1
        else:
            self.same_choice_streak = 1
            self.last_choice_idx = choice_idx

        if self.same_choice_streak >= 3:
            self.status_var.set("⛔ Cooldown: Don't repeat the same option 3 times in a row.")
            self._log("Cooldown triggered. Choose a different options.")
            return
        
        if effect.get("key_required", 0) == 1 and self.keys <= 0:
            self.status_var.set("🗝 You need a Gold key for that option.")
            self._log("Blocked choice: Missing Gold Key.")
            return
        
        consumed_key = False
        if effect.get("key_required", 0) == 1 and self.keys > 0:
            self.keys -= 1
            consumed_key = True
        
        mult = self.difficulty_multiplier()
        applied_changes = {}

        shield_blocked = False

        for stat, delta in effect.items():
            if stat == "key_required":
                continue

            if stat in ("potion", "shield", "key"):
                self._apply_inventory_delta(stat, delta)
                applied_changes[stat] = delta
                continue

            scaled = int(round(delta * mult)) if delta < 0 else delta

            if stat == "health" and scaled < 0 and self.shields > 0 and not shield_blocked:
                self.shields -= 1
                shield_blocked = True
                applied_changes["shield_used"] = -1
                applied_changes["health"] = 0
                continue
            new_val = self._clamp(getattr(self,stat) + scaled)
            setattr(self, stat, new_val)
            applied_changes[stat] = scaled
        
        change_str = ", ".join([f"{k}:{v:+d}" for k, v in applied_changes.items()])
        if consumed_key:
            change_str = "key:-1, " + change_str

        self._log(f"Round {self.round} - {choice_label} -> {change_str}")

        if self._check_game_over():
            return
        
        self._render()
        self.next_event()

    def _check_game_over(self) -> bool:
        for stat in ["money", "health", "energy", "reputation"]:
            if getattr(self, stat) <= 0:
                self.status_var.set("💀 Game Over!")
                self._log(f"GAME OVER: {stat.title()} hit 0.")
                self.game_over =True
                self._disabled_choices()
                self._render()
                return True
        return False
    
    def restart(self):
        self._reset_game()
        self._enable_choices()
        self.event_text.set("")
        self.status_var.set("Restarted. Good luck!")
        self.config(state="normal")
        self.log.delete("1.0", "end")
        self.log.config(state="disabled")
        self._render()
        self.next_event()

if __name__=="__main__":
    root = tk.Tk()
    try:
        style = ttk.Style()
        style.theme_use("clam")
    except Exception:
        pass

    app = DecisionDungeon(root)
    root.mainloop()
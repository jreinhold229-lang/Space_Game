"""Tkinter front end. All mutations go through the existing console commands."""
import tkinter as tk
from tkinter import ttk, messagebox
from tkinter.scrolledtext import ScrolledText

from .battle_gui import BattleWindow
from .land_board import open_ground_map
from . import encounter, combat, orders, production, planets
from .planets import INK, PANEL, DIM, TEXT, AQUA, GOLD, RED
from .__main__ import command

BUTTON = "#223955"
FONT = ("Helvetica", -14)
BOLD = ("Helvetica", -14, "bold")


def row(parent, color=PANEL):
    frame = tk.Frame(parent, bg=color)
    frame.pack(fill="x", pady=3)
    return frame


def label(parent, text="", color=TEXT, font=FONT):
    widget = tk.Label(parent, text=text, fg=color, bg=parent["bg"], font=font,
                      anchor="w", justify="left")
    widget.pack(side="left", padx=4)
    return widget


def button(parent, text, fn, accent=False):
    widget = tk.Button(parent, text=text, command=fn, font=BOLD, relief="flat",
                       bg=AQUA if accent else BUTTON, fg=INK if accent else TEXT,
                       activebackground=GOLD, activeforeground=INK, cursor="hand2",
                       borderwidth=0, padx=8, pady=6, disabledforeground="#8190a8")
    widget.pack(side="left", padx=3, fill="x", expand=True)
    return widget


def combo(parent, values, width=12):
    box = ttk.Combobox(parent, values=values, width=width, state="readonly", font=FONT)
    if values:
        box.current(0)
    box.pack(side="left", padx=4, pady=3)
    return box


class CommandDeck:
    def __init__(self, root):
        self.root = root
        self.game = planets.scenario()
        self.selected = "KORA"
        self.fleet = "F1"
        self.mode = "Fleet"
        self.items = {"gather": "ore", "produce": "missile"}
        root.title("Vesper Drift  /  Orbital command")
        root.configure(bg=INK)
        root.geometry(f"{min(1260, root.winfo_screenwidth()-30)}x{min(850, root.winfo_screenheight()-80)}")
        root.minsize(930, 640)
        root.protocol("WM_DELETE_WINDOW", self.close)
        top = row(root, INK)
        label(top, "  VESPER DRIFT", AQUA, ("Helvetica", -21, "bold"))
        self.status = label(top, "", TEXT, BOLD)
        button(top, "Intel", lambda: self.report("Fleet intelligence", command(self.game, "fleets")))
        button(top, "Preview", lambda: self.report("Turn forecast", command(self.game, "preview")))
        button(top, "End turn", lambda: self.run("end"), True)

        foot = tk.Frame(root, bg=INK, pady=6)
        foot.pack(side="bottom", fill="x", padx=9)
        label(foot, "COMMAND", DIM, BOLD)
        self.entry = tk.Entry(foot, bg=PANEL, fg=TEXT, insertbackground=AQUA,
                              relief="flat", font=FONT, width=26)
        self.entry.pack(side="left", fill="both", expand=True, padx=6)
        self.entry.bind("<Return>", lambda event: self.submit())
        button(foot, "Send", self.submit)
        button(foot, "Help", lambda: self.run("help"))
        button(foot, "History", lambda: self.report("Battle history", command(self.game, "history")))

        side = tk.Frame(root, width=354, bg=PANEL, padx=9, pady=6)
        side.pack(side="right", fill="y", padx=(0, 10))
        side.pack_propagate(False)
        tabs = row(side)
        self.tabs = {}
        for name in ("Fleet", "Army", "Industry"):
            self.tabs[name] = button(tabs, name, lambda n=name: self.switch(n))
        self.controls = tk.Frame(side, bg=PANEL)
        self.controls.pack(fill="x")

        buttons = tk.Frame(side, bg=PANEL)
        buttons.pack(side="bottom", fill="x", pady=3)
        button(buttons, "Undo last", self.undo)
        button(buttons, "Clear", lambda: self.run("clear"))
        button(buttons, "Inventory", lambda: self.run("stock"))
        label(row(side), "PENDING ORDERS", DIM, BOLD)
        self.queue = tk.Listbox(side, font=FONT, bg=INK, fg=TEXT, selectbackground=BUTTON,
                                relief="flat", height=3, highlightthickness=0)
        self.queue.pack(fill="both", expand=True, padx=4)
        self.queue.bind("<Double-Button-1>", self.cancel)

        left = tk.Frame(root, bg=INK)
        left.pack(fill="both", expand=True, padx=10)
        self.log = ScrolledText(left, bg=PANEL, fg=TEXT, relief="flat", font=FONT,
                                height=4, padx=9, pady=6, wrap="word", state="disabled")
        self.log.pack(side="bottom", fill="x")
        self.log.tag_configure("error", foreground=RED)
        self.log.tag_configure("turn", foreground=GOLD)
        legend = row(left, INK)
        label(legend, "SECTOR  01", DIM, BOLD)
        label(legend, "Selected", GOLD)
        label(legend, "Reachable / FED", AQUA)
        label(legend, "Raiders", RED)
        self.canvas = tk.Canvas(left, bg=INK, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Configure>", self.draw)
        self.canvas.bind("<Button-1>", self.click)
        self.refresh()
        self.write("Click a planet, choose a fleet and queue a jump. End turn opens combat in hostile orbit.")

    def close(self):
        if messagebox.askyesno("Exit game", "Discard this session and close?", parent=self.root):
            self.root.destroy()

    def write(self, text, tag="normal"):
        self.log.configure(state="normal")
        self.log.insert("end", text + "\n", tag)
        self.log.see("end")
        self.log.configure(state="disabled")

    def report(self, title, text):
        window = tk.Toplevel(self.root, bg=PANEL)
        window.title(title)
        body = ScrolledText(window, bg=INK, fg=TEXT, padx=12, pady=12, relief="flat",
                            width=78, height=22, wrap="word", font=FONT)
        body.pack(fill="both", expand=True)
        body.insert("1.0", text)
        body.configure(state="disabled")
        window.bind("<Escape>", lambda event: window.destroy())

    def submit(self):
        if self.run(self.entry.get().strip()):
            self.entry.delete(0, "end")

    def run(self, line):
        verb = line.split()[0].lower() if line.split() else ""
        if verb in ("auto", "suggest", "help"):
            self.report("Campaign orders", "Click a planet to inspect routes. Choose F1 or F2, then jump.\n"
                        "jump F1 KORA | move A1 ARGO | gather ore 10 | produce steel 1\n"
                        "deploy F1 corvette | repair F1 | queue | cancel 1 | clear | preview | end\n"
                        "idea TEXT | submit JSON | stock | recipes | history\n"
                        "Combat opens automatically on arrival. Use AI round inside battle.")
            return True
        try:
            reply = command(self.game, line)
        except ValueError as exc:
            self.write(str(exc), "error")
            return False
        if line.split() and line.split()[0].lower() in ("idea", "preview", "stock", "help", "history", "suggest", "recipes", "fleets"):
            self.report(line.split()[0].title(), reply)
        else:
            self.write(reply, "turn" if line.lower() == "end" else "normal")
        if verb == "end" and encounter.contacts(self.game):
            self.refresh()
            for loc in encounter.contacts(self.game):
                battle = encounter.Battle(self.game, loc)
                BattleWindow(self.root, battle)
                self.write(f"{loc} / {battle.outcome}", "turn")
            encounter.complete(self.game)
            self.write(f"Turn {self.game['turn']}", "turn")
        self.refresh()
        return True

    def undo(self):
        if self.queue.size():
            self.run(f"cancel {self.queue.size()}")

    def cancel(self, event):
        if self.queue.curselection():
            self.run(f"cancel {self.queue.curselection()[0]+1}")

    def click(self, event):
        name = planets.hit(self.canvas.winfo_width(), self.canvas.winfo_height(), event.x, event.y)
        if name:
            self.selected = name
            self.refresh()

    def switch(self, mode):
        self.mode = mode
        self.refresh()

    def choose(self, key):
        self.fleet = key
        self.refresh()

    def draw(self, event=None):
        planets.draw(self.canvas, self.future, self.selected, self.fleet,
                    self.destinations)

    def refresh(self):
        pending = self.game["players"]["FED"]["orders"]
        self.future, lines, self.actions = orders.plan(self.game, "FED", pending)
        self.stock = self.future["players"]["FED"]["resources"]
        goods = self.stock["industrial"]
        self.status.configure(text=f"   TURN {self.game['turn']:02}     Missiles {goods.get('missile', 0)}     Torpedoes {goods.get('torpedo', 0)}")
        self.queue.delete(0, "end")
        for i, line in enumerate(lines, 1):
            self.queue.insert("end", f" {i}.  {line}")
        if lines:
            self.queue.see("end")
        for widget in self.controls.winfo_children():
            widget.destroy()
        for key, tab in self.tabs.items():
            tab.configure(bg=AQUA if key == self.mode else BUTTON, fg=INK if key == self.mode else TEXT)
        self.destinations = planets.reachable(self.future, self.fleet, self.actions)
        label(row(self.controls), f"SECTOR   /   {self.selected}", GOLD, BOLD)
        contacts = [k for k, f in self.future["fleets"].items()
                    if f["ships"] and f["loc"] == self.selected]
        label(row(self.controls), "In orbit    " + ("   ".join(contacts) or "No fleets"), DIM)
        world = planets.WORLDS[self.selected]
        label(row(self.controls), world["region"] + "  /  " + world["economy"], DIM)
        if self.mode == "Fleet":
            self.navy()
        elif self.mode == "Industry":
            self.industry(pending)
        else:
            self.army(pending)
        self.draw()

    def navy(self):
        parent = self.controls
        fleets = self.future["fleets"]
        f = fleets[self.fleet]
        strip = row(parent)
        for key, other in fleets.items():
            if other["owner"] == "FED":
                button(strip, f"{key}   /   {other['loc']}", lambda k=key: self.choose(k), key == self.fleet)
        ships = tk.Listbox(parent, bg=INK, fg=TEXT, font=FONT, height=3,
                           highlightthickness=0, relief="flat")
        ships.pack(fill="x", padx=4, pady=3)
        for s in f["ships"]:
            h, b = combat.STATS[s["kind"]][:2]
            ships.insert("end", f" {s['kind'].title()}    Hull {s['hull']}/{h}    Shield {s['shields']}/{b}")
        if not f["ships"]:
            ships.insert("end", " Empty fleet. Deploy at Aster.")
        k = self.fleet
        ready = k not in self.actions and bool(f["ships"])
        def action(bar, title, order, enabled):
            widget = button(bar, title, lambda: self.run(order))
            if not enabled:
                widget.configure(state="disabled")
        action(row(parent), f"Jump {k} to {self.selected}", f"jump {k} {self.selected}",
               self.selected in self.destinations)
        bar = row(parent)
        action(bar, "Repair at Aster", f"repair {k}", ready and f["loc"] == "ASTER")
        button(bar, "Routes", lambda: self.report(self.selected.title(), "Direct routes\n" +
               "\n".join(self.game["routes"][self.selected])))
        bar = row(parent)
        owned = [name for name in combat.STATS if self.stock["industrial"].get(name)]
        ship = combo(bar, owned, 16)
        deploy = button(bar, "Deploy", lambda: self.run(f"deploy {k} {ship.get()}"))
        if not owned or f["loc"] != "ASTER" or k in self.actions:
            deploy.configure(state="disabled")
        label(row(parent), "Order committed" if k in self.actions else "Combat begins on hostile arrival.", DIM)

    def army(self, pending):
        button(row(self.controls), "Ground map", lambda: open_ground_map(self.root, self.selected))
        moved = {o["unit"] for o in pending if o["action"] == "move"}
        self.destinations = set()
        for key, unit in self.future["military_units"].items():
            if unit["owner"] != "FED":
                continue
            label(row(self.controls), f"{key}   /   {unit['loc']}   /   {unit['troops']} troops", AQUA, BOLD)
            routes = self.future["routes"][unit["loc"]] if key not in moved else []
            self.destinations.update(routes)
            move = button(row(self.controls), f"Move {key} to {self.selected}",
                          lambda k=key: self.run(f"move {k} {self.selected}"))
            if self.selected not in routes:
                move.configure(state="disabled")

    def industry(self, pending):
        parent = self.controls
        left = self.future["players"]["FED"]["capacities"]["gather"] - sum(
            o["quantity"] for o in pending if o["action"] == "gather")
        label(row(parent), f"Gathering available   /   {left}", AQUA, BOLD)
        for verb, items in [("gather", sorted(production.NATURAL)),
                            ("produce", sorted(production.RECIPES))]:
            bar = row(parent)
            item = combo(bar, items, 21)
            item.set(self.items[verb])
            item.bind("<<ComboboxSelected>>",
                      lambda e, v=verb: self.items.update({v: e.widget.get()}))
            count = tk.Spinbox(bar, from_=1, to=1000000, width=6, font=FONT)
            count.pack(side="left", padx=4)
            tools = row(parent)
            button(tools, verb.title(), lambda v=verb, i=item, n=count: self.run(f"{v} {i.get()} {n.get()}"))
            if verb == "produce":
                button(tools, "Recipe", lambda i=item: self.run("recipes " + i.get()))
        button(row(parent), "Projected inventory", lambda: self.report("Projected inventory", command(self.future, "stock")))


def main():
    root = tk.Tk()
    CommandDeck(root)
    root.mainloop()


if __name__ == "__main__":
    main()

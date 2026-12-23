"""Modal tactical display. Campaign widgets are locked while this window is open."""
import tkinter as tk
from math import sqrt, pi, cos, sin
from tkinter.scrolledtext import ScrolledText
from . import encounter, combat
from .planets import AQUA, RED, GOLD, INK, PANEL, TEXT


def centers(w,h):
    size = min((w-16)/(7*sqrt(3)),(h-16)/11)
    return size, {(q,r):(w/2+size*sqrt(3)*(q+r/2),h/2+size*1.5*r)
                  for q,r in encounter.CELLS}


class BattleWindow:
    def __init__(self, root, battle):
        self.b = battle
        self.key = battle.team("FED")[0]
        self.target = battle.team("RAID")[0]
        win = self.win = tk.Toplevel(root, bg=INK)
        win.title("Orbital battle • " + battle.loc.title())
        win.geometry("900x610")
        win.minsize(760,530)
        win.transient(root)
        win.protocol("WM_DELETE_WINDOW", self.close)
        side = tk.Frame(win,bg=PANEL,padx=9,pady=8,width=278)
        side.pack(side="right",fill="y")
        side.pack_propagate(False)
        self.info = tk.Label(side,bg=PANEL,fg=TEXT,justify="left",anchor="w",font=("Helvetica",-14))
        self.info.pack(fill="x")
        for group in [("Guns","Salvo","Torpedo"),("Guard","Withdraw"),("Resolve round","AI round")]:
            bar = tk.Frame(side,bg=PANEL)
            bar.pack(fill="x",pady=3)
            for name in group:
                tk.Button(bar,text=name,command=lambda n=name:self.act(n),
                          bg=AQUA if name=="Resolve round" else "#274363",
                          fg=INK if name=="Resolve round" else TEXT,
                          font=("Helvetica",-13,"bold"),relief="flat",pady=6).pack(
                              side="left",expand=True,fill="x",padx=2)
        self.log = ScrolledText(side,bg=INK,fg=TEXT,width=24,height=5,wrap="word",
                                font=("Helvetica",-13),state="disabled")
        self.log.pack(fill="both",expand=True,pady=5)
        tk.Button(side,text="Close after battle",command=self.close).pack(fill="x")
        self.canvas = tk.Canvas(win,bg=INK,highlightthickness=0)
        self.canvas.pack(fill="both",expand=True)
        self.canvas.bind("<Configure>", self.draw)
        self.canvas.bind("<Button-1>", self.click)
        self.write("Select a friendly fleet. Click a lit hex to move one step. Select a red fleet within 2 hexes and choose a weapon. Order each fleet, then resolve. AI round handles any remaining orders.")
        self.draw()
        win.wait_visibility()
        win.grab_set()
        root.wait_window(win)

    def write(self, text):
        self.log.configure(state="normal")
        self.log.insert("end",text+"\n")
        self.log.see("end")
        self.log.configure(state="disabled")

    def close(self):
        if self.b.outcome:
            self.win.destroy()
        else:
            self.write("Finish the battle or choose Withdraw to return to the planet map.")

    def click(self,event):
        if self.b.outcome:
            return
        size, points = centers(self.canvas.winfo_width(),self.canvas.winfo_height())
        for cell,(x,y) in points.items():
            dx,dy = abs(event.x-x),abs(event.y-y)
            if dx > sqrt(3)*size/2 or dy+dx/sqrt(3)>size:
                continue
            unit = next((k for k,p in self.b.pos.items() if p==cell),None)
            if unit in self.b.team("FED"):
                self.key = unit
            elif unit:
                self.target = unit
            else:
                try:
                    self.b.move(self.key,cell)
                except ValueError as exc:
                    self.write(str(exc))
            self.draw()
            return

    def act(self,name):
        b = self.b
        if b.outcome:
            return
        try:
            if name == "Withdraw":
                self.write("\n".join(b.retreat()))
            elif name in ("Resolve round","AI round"):
                self.write("\n".join(b.resolve(name=="AI round")))
                if not b.outcome:
                    self.key,self.target = b.team("FED")[0],b.team("RAID")[0]
            else:
                b.order(self.key,self.target,name.lower())
                self.write(f"{self.key} ordered {name}")
        except ValueError as exc:
            self.write(str(exc))
        if b.outcome:
            self.write(b.outcome + ". Close to return to the campaign.")
        self.draw()

    def draw(self,event=None):
        c,b = self.canvas,self.b
        c.delete("all")
        stock = b.game["players"]["FED"]["resources"]["industrial"]
        lines = [f"{b.loc.title()}   /   Round {b.round}",
                 f"Missiles {stock.get('missile',0)}    Torpedoes {stock.get('torpedo',0)}"]
        if b.outcome:
            lines.append(b.outcome)
        else:
            d = encounter.distance(b.pos[self.key],b.pos[self.target])
            lines.append(f"{self.key} → {self.target}    Distance {d} / range 2")
        for k in b.pos:
            ships = b.game["fleets"][k]["ships"]
            lines.append(f"{k}   Hull {sum(s['hull'] for s in ships)}   Shields {sum(s['shields'] for s in ships)}   {b.used.get(k,{}).get('action','')}")
        self.info.configure(text="\n".join(lines))
        if c.winfo_width()<100:
            return
        size,points = centers(c.winfo_width(),c.winfo_height())
        for cell,(x,y) in points.items():
            corners = []
            for i in range(6):
                corners.extend((x+(size-2)*sin(i*pi/3),y+(size-2)*cos(i*pi/3)))
            lit = not b.outcome and cell in b.steps(self.key)
            c.create_polygon(corners,fill="#164345" if lit else PANEL,outline=AQUA if lit else "#304968")
        for k,cell in b.pos.items():
            x,y = points[cell]
            color = AQUA if k in b.team("FED") else RED
            r = size*.57
            c.create_oval(x-r,y-r,x+r,y+r,fill=INK,outline=GOLD if k in (self.key,self.target) else color,width=3)
            c.create_text(x,y,text=k,fill=color,font=("Helvetica",-16,"bold"))

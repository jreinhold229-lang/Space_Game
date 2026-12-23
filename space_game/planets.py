"""The Vesper Drift route graph, shared by travel rules and the planet canvas."""
import json
from pathlib import Path
from random import Random
from . import orders, combat

DATA = json.loads(Path(__file__).with_name("Vesper_Drift_55.json").read_text())
WORLDS = {k.upper(): v for k, v in DATA["planets"].items()}
LINKS = [(a.upper(), b.upper()) for a, b in DATA["routes"]]
AQUA, RED, GOLD = "#62e6ce", "#ff877c", "#ffcd76"
INK, PANEL, TEXT, DIM = "#091221", "#101f33", "#ebf4ff", "#9eb4ce"



def scenario():
    g = orders.scenario()
    g["campaign"] = True
    g["routes"] = {k: [] for k in WORLDS}
    for a, b in LINKS:
        g["routes"][a].append(b)
        g["routes"][b].append(a)
    for k, name in zip(("F1", "F2", "R1", "R2"), ("ASTER","ASTER","KORA","LYRA")):
        g["fleets"][k]["loc"] = name
    g["military_units"]["A1"]["loc"] = "ASTER"
    g["military_units"]["A2"]["loc"] = "ARGO"
    g["yards"] = {"FED":"ASTER", "RAID":"LYRA"}
    return g


def layout(w, h):
    xs = [v["x"] for v in WORLDS.values()]
    ys = [v["y"] for v in WORLDS.values()]
    return {k: (34+(v["x"]-min(xs))*(w-68)/(max(xs)-min(xs)),
                28+(v["y"]-min(ys))*(h-62)/(max(ys)-min(ys)))
            for k,v in WORLDS.items()}


def hit(w,h,x,y):
    centers = layout(w,h)
    def gap(k):
        a,b = centers[k]
        return (a-x)**2 + (b-y)**2
    name = min(centers, key=gap)
    return name if gap(name) <= 22**2 else None


def reachable(game, fleet, actions):
    f = game["fleets"][fleet]
    if fleet in actions or not combat.jumps(f):
        return []
    return game["routes"][f["loc"]]


def planet(c, x, y, size, index):
    """Layer a lit hemisphere over a shadow disc and add occasional rings."""
    palette = [("#436694", "#83c4eb"), ("#995445", "#fead73"),
               ("#645290", "#b9a3fa"), ("#376e74", "#86daca"),
               ("#7b869b", "#d3d8e4"), ("#ab763a", "#ffda85")]
    dark, light = palette[index % len(palette)]
    r = size
    c.create_oval(x-r, y-r, x+r, y+r, fill=dark, outline="")
    c.create_oval(x-r, y-r, x+.58*r, y+.62*r, fill=light, outline="")
    if index % 4 == 0:
        c.create_line(x-1.55*r, y+.35*r, x-r, y+.48*r, x+r, y-.22*r,
                      x+1.55*r, y-.63*r, smooth=True, fill=light, width=2)
    c.create_oval(x-.56*r, y-.62*r, x-.32*r, y-.38*r, fill=TEXT, outline="")


def draw(canvas, game, selected, fleet, destinations):
    w,h = canvas.winfo_width(),canvas.winfo_height()
    canvas.delete("all")
    if min(w,h) < 100:
        return
    centers = layout(w,h)
    rng = Random(73)
    for _ in range(240):
        x,y = rng.randrange(w),rng.randrange(h)
        canvas.create_line(x,y,x+1,y+1,fill="#364968")
    origin = game["fleets"][fleet]["loc"]
    for a,b in LINKS:
        active = origin in (a,b) and (a in destinations or b in destinations)
        canvas.create_line(*centers[a],*centers[b], fill=AQUA if active else "#38516e",
                           width=2 if active else 1)
    size = min(13, max(7, int(min(w/67,h/49))))
    for i,(name,(x,y)) in enumerate(centers.items()):
        local = [k for k,f in game["fleets"].items() if f["loc"] == name and f["ships"]]
        if name in destinations or name == selected or local:
            edge = GOLD if name == selected else RED if any(k.startswith("R") for k in local) else AQUA
            r = size+4
            canvas.create_oval(x-r,y-r,x+r,y+r,outline=edge,width=2,fill=INK)
        planet(canvas,x,y,size,i)
        canvas.create_text(x,y+size+10,text=name.title(),fill=GOLD if selected==name else TEXT,
                           font=("Helvetica",-min(13,size+2),"bold"))
        if local:
            canvas.create_text(x,y-size-11,text=" ".join(local),fill=RED if local[0][0]=="R" else AQUA,
                               font=("Helvetica",-11,"bold"))

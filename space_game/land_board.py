"""Seeded arid terrain. Run directly or with python -m space_game.land_board."""
from dataclasses import dataclass
import math
import random
import tkinter as tk
from tkinter import ttk

COLS, ROWS = 21, 13
COLORS = {
    "Floodplain": "#bfc79a", "Sand flats": "#e6cd94",
    "Stony plain": "#d3b180", "Foothills": "#c19370", "Mountains": "#a78378",
}
WATER = "#286b82"
INK = "#282822"
Cell = tuple[int, int]  # zero-based (column, row), odd rows stagger right


@dataclass(frozen=True)
class Tile:
    elevation: int  # metres
    terrain: str


@dataclass
class Board:
    seed: str
    tiles: dict[Cell, Tile]
    river: tuple[Cell, ...]  # upstream to downstream


def coordinate(cell):
    col, row = cell
    return f"{chr(65 + col)}{row + 1:02}"


def neighbors(cell):
    col, row = cell
    diagonal = col + (1 if row % 2 else -1)
    candidates = ((col-1, row), (col+1, row), (col, row-1), (diagonal, row-1),
                  (col, row+1), (diagonal, row+1))
    return [p for p in candidates if 0 <= p[0] < COLS and 0 <= p[1] < ROWS]


def generate_board(seed):
    """Build a valley floor, sloping banks and a broken ridge on one flank."""
    rng = random.Random(str(seed))
    phase = rng.uniform(0, math.tau)
    mid = rng.uniform(7, 13)
    river = []
    for row in range(ROWS):
        target = mid + 2.7 * math.sin(row * 0.47 + phase)
        if river:
            options = [p for p in neighbors(river[-1]) if p[1] == row]
            cell = min(options, key=lambda p: abs(p[0] + 0.5*(row % 2) - target))
        else:
            cell = (round(target), row)
        river.append(cell)

    ridge_side = rng.choice((-1, 1))
    ridge_offset = rng.uniform(5, 7)
    ridge_phase = rng.uniform(0, math.tau)
    reversed_flow = rng.choice((True, False))
    tiles = {}
    for row, (channel, _) in enumerate(river):
        upstream = row if reversed_flow else ROWS - 1 - row
        floor = 24 + upstream * 6
        crest = ridge_offset + 1.2 * math.sin(row * 0.34 + ridge_phase)
        peak = 700 + 260 * math.cos(row * 0.53 + phase)
        for col in range(COLS):
            bank = col - channel
            distance = abs(bank)
            # The ridge fades into the alluvial floor at the channel.
            ridge = peak * math.exp(-((bank * ridge_side - crest) / 2.4) ** 2)
            relief = distance * 13 + ridge + rng.uniform(-7, 7)
            elevation = floor + (round(relief) if distance else 0)
            if distance <= 1:
                terrain = "Floodplain"
            elif elevation >= 630:
                terrain = "Mountains"
            elif elevation >= 290:
                terrain = "Foothills"
            elif elevation >= 175:
                terrain = "Stony plain"
            else:
                terrain = "Sand flats"
            tiles[col, row] = Tile(elevation, terrain)
    if reversed_flow:
        river.reverse()
    return Board(str(seed), tiles, tuple(river))


def layout(width, height):
    """Fit a complete pointy-top board including both staggered edges."""
    across = math.sqrt(3) * (COLS + 0.5)
    high = 1.5 * (ROWS - 1) + 2
    radius = max(0, min((width - 20) / across, (height - 20) / high))
    left = (width - across * radius) / 2
    top = (height - high * radius) / 2
    pitch = math.sqrt(3) * radius
    centers = {(col, row): (left + pitch * (col + 0.5 + (row % 2)/2),
                            top + radius * (1 + 1.5 * row))
               for row in range(ROWS) for col in range(COLS)}
    return radius, centers


class TerrainView:
    def __init__(self, window, seed, title):
        self.window = window
        window.title(title)
        width = min(1500, window.winfo_screenwidth() - 56)
        height = min(930, window.winfo_screenheight() - 100)
        window.geometry(f"{width}x{height}")
        bar = ttk.Frame(window, padding=6)
        bar.pack(fill="x")
        ttk.Label(bar, text="Map seed").pack(side="left")
        self.seed = tk.StringVar(window, value=seed)
        entry = ttk.Entry(bar, textvariable=self.seed, width=19)
        entry.pack(side="left", padx=5)
        entry.bind("<Return>", lambda event: self.load())
        ttk.Button(bar, text="Load seed", command=self.load).pack(side="left")
        ttk.Button(bar, text="New map", command=self.new).pack(side="left", padx=4)
        legend = ttk.Frame(window, padding=(6, 2))
        legend.pack(fill="x")
        for name, color in COLORS.items():
            tk.Label(legend, text=name, bg=color, fg=INK, padx=4).pack(side="left")
        ttk.Label(legend, text=" ━ River", foreground=WATER).pack(side="left")
        self.status = ttk.Label(window, padding=6)
        self.status.pack(side="bottom", fill="x")
        self.canvas = tk.Canvas(window, bg="#f5f0e3", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Configure>", self.draw)
        self.canvas.bind("<Button-1>", self.select)
        self.load()

    def new(self):
        self.seed.set(str(random.SystemRandom().randrange(1_000_000_000)))
        self.load()

    def load(self):
        seed = self.seed.get().strip()
        if not seed:
            self.status.configure(text="Enter a seed or select New map.")
            return
        self.board = generate_board(seed)
        self.selected = None
        self.status.configure(text="Select a hex. Columns run A–U from left to right. Rows run 01–13 from top to bottom.")
        self.draw()

    def select(self, event):
        radius, centers = layout(self.canvas.winfo_width(), self.canvas.winfo_height())
        for cell, (x, y) in centers.items():
            dx, dy = abs(x-event.x), abs(y-event.y)
            if dx <= math.sqrt(3)*radius/2 and dy + dx/math.sqrt(3) <= radius:
                self.selected = cell
                tile = self.board.tiles[cell]
                details = f"{coordinate(cell)}   ·   {tile.terrain}   ·   {tile.elevation} m"
                if cell in self.board.river:
                    index = self.board.river.index(cell)
                    downstream = self.board.river[index+1:index+2]
                    details += "   ·   River flows to " + (coordinate(downstream[0]) if downstream else "map edge")
                self.status.configure(text=details)
                self.draw()
                return

    def draw(self, event=None):
        c = self.canvas
        c.delete("all")
        radius, centers = layout(c.winfo_width(), c.winfo_height())
        if radius < 1:
            return
        corners = [(radius * math.sin(i*math.pi/3), radius * math.cos(i*math.pi/3))
                   for i in range(6)]
        for cell, (x, y) in centers.items():
            points = [(x+dx, y+dy) for dx, dy in corners]
            c.create_polygon(points, fill=COLORS[self.board.tiles[cell].terrain],
                             outline="#8f806b")
            if cell == self.selected:
                selected_points = points
        river_points = [centers[cell] for cell in self.board.river]
        for index in (0, -1):
            x, y = river_points[index]
            offset = -radius if self.board.river[index][1] == 0 else radius
            river_points.insert(0 if index == 0 else len(river_points), (x, y+offset))
        c.create_line(river_points, fill=WATER, width=max(2, radius*0.17),
                      joinstyle="round")
        if self.selected is not None:
            c.create_polygon(selected_points, fill="", outline=INK, width=3)
        if radius >= 12:
            font = ("Helvetica", -min(17, max(9, int(radius*0.52))), "bold")
            for cell, (x, y) in centers.items():
                label = c.create_text(x, y, text=coordinate(cell), font=font, fill=INK)
                if cell in self.board.river:
                    backing = c.create_rectangle(c.bbox(label), fill=COLORS["Floodplain"], outline="")
                    c.tag_lower(backing, label)


def open_ground_map(parent, planet):
    window = tk.Toplevel(parent)
    return TerrainView(window, planet, f"{planet} / Ground map")


if __name__ == "__main__":
    root = tk.Tk()
    TerrainView(root, "Vesper", "Ground map")
    root.mainloop()

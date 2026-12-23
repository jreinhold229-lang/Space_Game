"""Orbit battles. The campaign clock stays paused until every contact is resolved."""
from . import combat, state

CELLS = [(q,r) for r in range(-3,4) for q in range(-3,4) if abs(q+r) <= 3]


def distance(a, b):
    x, y = a[0]-b[0], a[1]-b[1]
    return max(abs(x), abs(y), abs(x+y))


def contacts(game):
    sides = {}
    for f in game["fleets"].values():
        if f["ships"]:
            sides.setdefault(f["loc"], set()).add(f["owner"])
    return sorted(loc for loc, owners in sides.items() if len(owners) > 1)


def complete(game):
    if not contacts(game):
        state.advance_turn(game)


class Battle:
    def __init__(self, game, loc):
        self.game, self.loc = game, loc
        self.pos = {}
        self.round = 1
        self.used = {}
        self.moved = set()
        self.outcome = ""
        for side, sign in [("FED", -1), ("RAID", 1)]:
            for i, k in enumerate(self.team(side)):
                self.pos[k] = (sign*2, -sign+i)

    def team(self, side):
        return [k for k, f in self.game["fleets"].items() if f["owner"] == side
                and f["ships"] and f["loc"] == self.loc]

    def steps(self, key):
        if key in self.moved or key in self.used or key not in self.pos:
            return []
        return [p for p in CELLS if p not in self.pos.values() and distance(p,self.pos[key]) == 1]

    def move(self, key, p):
        if key not in self.team("FED") or p not in self.steps(key):
            raise ValueError("Choose an empty adjacent hex before firing.")
        self.pos[key] = p
        self.moved.add(key)

    def nearest(self, key, side):
        return min(self.team(side), key=lambda k: distance(self.pos[key], self.pos[k]))

    def approach(self, key, side):
        target = self.pos[self.nearest(key, side)]
        if distance(self.pos[key], target) > 2 and self.steps(key):
            self.pos[key] = min(self.steps(key), key=lambda p: distance(p, target))
            self.moved.add(key)

    def order(self, key, target, tactic):
        if key not in self.team("FED") or key in self.used:
            raise ValueError("Fleet unavailable or already ordered.")
        if tactic == "guard":
            self.used[key] = dict(action="guard")
            return
        if target not in self.team("RAID") or distance(self.pos[key], self.pos[target]) > 2:
            raise ValueError("Select a raider within two hexes.")
        combat.apply(self.game, "FED", dict(action="attack", fleet=key,
                     target=target, tactic=tactic), self.used)

    def auto_fire(self, side, enemy):
        for k in self.team(side):
            if k in self.used:
                continue
            target = self.nearest(k, enemy)
            if distance(self.pos[k], self.pos[target]) > 2:
                continue
            # Limit the existing AI's candidate set to this fleet and its closest enemy.
            view = dict(self.game, fleets={i: self.game["fleets"][i] for i in (k, target)})
            for proposal in combat.suggest(view, side, self.used):
                combat.apply(self.game, side, proposal, self.used)

    def resolve(self, auto=False):
        if self.outcome:
            raise ValueError("Battle already finished.")
        if auto:
            for k in self.team("FED"):
                self.approach(k, "RAID")
        for k in self.team("RAID"):
            self.approach(k, "FED")
        if auto:
            self.auto_fire("FED", "RAID")
        self.auto_fire("RAID", "FED")
        log = combat.resolve(self.game, self.used, recharge=False)
        if log:
            self.game["event_log"][-1]["report"].insert(0, f"{self.loc} round {self.round}")
        self.pos = {k:p for k,p in self.pos.items() if self.game["fleets"][k]["ships"]}
        self.moved.clear()
        self.used.clear()
        self.round += 1
        friendly, enemy = self.team("FED"), self.team("RAID")
        if not friendly or not enemy:
            self.outcome = "Victory" if friendly else "Defeat" if enemy else "Mutual destruction"
        elif self.round > 30:
            return log + self.retreat()
        return log or ["Fleets maneuvered. No shots fired."]

    def retreat(self):
        if self.outcome:
            raise ValueError("Battle already finished.")
        stock = self.game["players"]["FED"]["resources"]["industrial"]
        for k in self.team("FED"):
            action = self.used.get(k, {})
            if action.get("ammo"):
                item = "torpedo" if action["tactic"] == "torpedo" else "missile"
                stock[item] += action["ammo"]
            self.game["fleets"][k]["loc"] = self.game["origins"][k]
        self.outcome = "Withdrew to previous orbit"
        return [self.outcome]

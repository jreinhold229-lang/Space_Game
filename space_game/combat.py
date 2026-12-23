"""Fleet orders and deterministic, simultaneous orbital battles."""
from . import production, resources

# Hull, shields, armor, gun damage, launchers, missile defense
STATS = {
    "fighter": (5, 0, 0, 3, 0, 1),
    "bomber": (7, 0, 0, 1, 2, 0),
    "gunship": (12, 0, 1, 6, 0, 0),
    "landing_craft": (14, 0, 2, 0, 0, 0),
    "boarding_ship": (18, 0, 3, 0, 0, 0),
    "freighter": (24, 0, 0, 0, 0, 0),
    "support_ship": (32, 0, 1, 0, 0, 0),
    "corvette": (16, 5, 1, 7, 0, 1),
    "frigate": (28, 10, 2, 10, 2, 3),
    "destroyer": (36, 15, 2, 14, 6, 1),
    "interdictor": (48, 20, 3, 10, 0, 1),
    "cruiser": (64, 25, 4, 30, 4, 2),
    "carrier": (80, 35, 3, 14, 0, 4),
    "battleship": (120, 50, 7, 68, 8, 3),
    "dreadnought": (180, 80, 10, 110, 12, 5),
}
FORMS = [
    dict(action="jump", fleet="F1", target="MARS"),
    dict(action="attack", fleet="F1", target="R1", tactic="salvo"),
    dict(action="guard", fleet="F1"),
    dict(action="deploy", fleet="F1", product="corvette"),
    dict(action="repair", fleet="F1"),
]
TACTICS = ("guns", "salvo", "torpedo")


def ship(kind):
    hull, shields = STATS[kind][:2]
    return dict(kind=kind, hull=hull, shields=shields)


def fleet(owner, loc, *ships):
    return dict(owner=owner, loc=loc, ships=[ship(k) for k in ships])


def setup(game):
    rival = resources.new_player("Raiders")
    rival.update(orders=[])
    game["players"]["RAID"] = rival
    game["yards"] = {"FED": "SOL", "RAID": "CERES"}
    for player in game["players"].values():
        player["resources"]["industrial"].update(missile=12, torpedo=4)
    game["fleets"] = {
        "F1": fleet("FED", "SOL", "corvette", "destroyer"),
        "F2": fleet("FED", "SOL", "frigate"),
        "R1": fleet("RAID", "MARS", "corvette", "frigate"),
        "R2": fleet("RAID", "CERES", "frigate", "destroyer"),
    }


def describe(game):
    lines = []
    for key, f in game["fleets"].items():
        ships = []
        for s in f["ships"]:
            k = s["kind"]
            h, b = STATS[k][:2]
            ships.append(f"{k} H{s['hull']}/{h} S{s['shields']}/{b}")
        lines.append(f"{key} {f['owner']} {f['loc']} | " + (", ".join(ships) or "empty"))
    return "\n".join(lines)


def spend(game, actor, item, amount):
    stock = game["players"][actor]["resources"]["industrial"]
    if stock.get(item, 0) < amount:
        raise ValueError(f"Requires {amount} {item}")
    stock[item] -= amount


def jumps(f):
    slots = 0
    for s in f["ships"]:
        parts = production.RECIPES[s["kind"]][1]
        slots += parts.get("hangar", 0) - int("hyperdrive" not in parts)
    return bool(f["ships"]) and slots >= 0


def apply(game, actor, order, actions):
    """Reserve ammo and record fire orders. Do not inflict damage during planning."""
    key, verb = order["fleet"], order["action"]
    f = game["fleets"].get(key)
    if not f or f["owner"] != actor or key in actions:
        raise ValueError("Fleet unavailable or already committed")
    if verb in ("deploy", "repair"):
        if f["loc"] != game["yards"][actor]:
            raise ValueError("Return to your shipyard first")
        if verb == "deploy":
            kind = order["product"]
            if kind not in STATS:
                raise ValueError("Expected a spaceship product")
            spend(game, actor, kind, 1)
            f["ships"].append(ship(kind))
            return f"Deploy {kind} to {key}"
        damage = sum(STATS[s["kind"]][0] - s["hull"] for s in f["ships"])
        if not damage:
            raise ValueError("No damaged hulls")
        cost = (damage + 9) // 10
        spend(game, actor, "steel", cost)
        for s in f["ships"]:
            s["hull"] = STATS[s["kind"]][0]
        actions[key] = dict(action="repair")
        return f"Repair {key} for {cost} steel"
    if not f["ships"]:
        raise ValueError("Empty fleet")
    target = order.get("target")
    if verb == "jump":
        if not jumps(f) or target not in game["routes"][f["loc"]]:
            raise ValueError("Need a direct route and hangar space for local craft")
        f["loc"] = target
        actions[key] = dict(action="jump")
        return f"{key} jump to {target}"
    if verb == "guard":
        actions[key] = dict(action="guard")
        return f"{key} guard"
    enemy = game["fleets"].get(target)
    if (not enemy or not enemy["ships"] or enemy["owner"] == actor
            or enemy["loc"] != f["loc"]):
        raise ValueError("Select a hostile fleet in the same system")
    tactic = order["tactic"]
    if tactic not in TACTICS:
        raise ValueError("Choose guns, salvo or torpedo")
    guns = sum(STATS[s["kind"]][3] for s in f["ships"])
    racks = sum(STATS[s["kind"]][4] for s in f["ships"])
    if not guns:
        raise ValueError("Fleet is unarmed")
    ammo = 0
    if tactic != "guns":
        if not racks:
            raise ValueError("No launchers")
        ammo = racks if tactic == "salvo" else (racks + 1) // 2
        spend(game, actor, "missile" if tactic == "salvo" else "torpedo", ammo)
    actions[key] = dict(action=verb, target=target, tactic=tactic, ammo=ammo)
    return f"{key} attack {target} with {tactic} ({ammo} rounds)"


def suggest(game, actor, committed):
    """Local commander focuses the weakest contact. Reserve shared ammo in ID order."""
    stock = game["players"][actor]["resources"]["industrial"].copy()
    proposals = []
    for key, f in sorted(game["fleets"].items()):
        if f["owner"] != actor or key in committed or not f["ships"]:
            continue
        contacts = [(sum(s["hull"] + s["shields"] for s in other["ships"]), k)
                    for k, other in game["fleets"].items() if other["ships"]
                    and other["owner"] != actor and other["loc"] == f["loc"]]
        if not contacts or not any(STATS[s["kind"]][3] for s in f["ships"]):
            continue
        target = min(contacts)[1]
        racks = sum(STATS[s["kind"]][4] for s in f["ships"])
        enemy = game["fleets"][target]
        options = {"guns": 0}
        if racks and stock.get("missile", 0) >= racks:
            options["salvo"] = bonus_damage(enemy, "salvo", racks)
        torpedoes = (racks + 1) // 2
        if racks and stock.get("torpedo", 0) >= torpedoes:
            options["torpedo"] = bonus_damage(enemy, "torpedo", torpedoes)
        tactic = max(options, key=options.get)
        if tactic == "salvo":
            stock["missile"] -= racks
        elif tactic == "torpedo":
            stock["torpedo"] -= torpedoes
        proposals.append(dict(action="attack", fleet=key, target=target, tactic=tactic))
    return proposals


def bonus_damage(enemy, tactic, ammo):
    if tactic == "salvo":
        screen = sum(STATS[s["kind"]][5] for s in enemy["ships"])
        return 4 * max(0, ammo - screen)
    if tactic == "torpedo":
        heavy = STATS[enemy["ships"][0]["kind"]][0] >= 36
        return ammo * (9 if heavy else 3)
    return 0


def damage(f, points):
    """Front ships screen the line. Armor applies once per ship per combined volley."""
    lost = []
    while points and f["ships"]:
        s = f["ships"][0]
        absorbed = min(s["shields"], points)
        s["shields"] -= absorbed
        points = max(0, points - absorbed - STATS[s["kind"]][2])
        hit = min(points, s["hull"])
        s["hull"] -= hit
        points -= hit
        if not s["hull"]:
            lost.append(f["ships"].pop(0)["kind"])
    return lost


def resolve(game, actions, recharge=True):
    fleets = game["fleets"]
    incoming, log = {}, []
    for key, a in sorted(actions.items()):
        if a["action"] != "attack":
            continue
        target = a["target"]
        guns = sum(STATS[s["kind"]][3] for s in fleets[key]["ships"])
        bonus = bonus_damage(fleets[target], a["tactic"], a["ammo"])
        incoming[target] = incoming.get(target, 0) + guns + bonus
        log.append(f"{key} -> {target} {a['tactic']} | {guns} guns + {bonus} ordnance")
    for key, f in fleets.items():
        if key in incoming:
            points = incoming[key]
            if actions.get(key, {}).get("action") == "guard":
                points //= 2
            lost = damage(f, points)
            log.append(f"{key} incoming {points}, lost {', '.join(lost) or 'none'}")
            if not f["ships"]:
                f["loc"] = game["yards"][f["owner"]]
                log.append(f"{key} destroyed")
        elif recharge:
            for s in f["ships"]:
                cap = STATS[s["kind"]][1]
                s["shields"] = min(cap, s["shields"] + (cap + 3) // 4)
    if log:
        game["event_log"].append(dict(type="battle", turn=game["turn"], report=log.copy()))
    return log

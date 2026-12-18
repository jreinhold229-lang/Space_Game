"""Abstract campaign operations. Strength and integrity use a 0–100 scale."""
from .resources import quantity

SHIP_TYPES = ("Fighter", "Bomber", "Gunship", "Landing craft", "Freighter",
              "Corvette", "Frigate", "Cruiser", "Destroyer", "Carrier",
              "Battleship", "Dreadnought", "Support ship", "Interdictor", "Boarding ship")
STAGES = ("Observation", "Interdiction", "Partial Blockade", "Orbital Blockade",
          "Close Blockade", "Siege", "Orbital Supremacy", "Planetary Isolation")


def ship_stats(kind):
    if kind not in SHIP_TYPES:
        raise ValueError(kind)
    return dict(type=kind, size=0, cost=0, maintenance=0, hull=0, armor=0,
                shields=0, shield_recharge=0, sublight_speed=0, maneuverability=0,
                hyperspace_speed=0, crew=0, troop_capacity=0, cargo_capacity=0,
                fighter_capacity=0, weapons=[], missiles=0, torpedoes=0)


def consume_fuel(unit, amount):
    if unit["fuel"] < quantity(amount):
        return False
    unit["fuel"] -= amount
    return True


def move_fleet(unit, destination, distance=1):
    if unit["strength"] <= 0 or not consume_fuel(unit, distance):
        return False
    unit["loc"] = destination
    return True


move_army = move_convoy = move_fleet


def calculate_battle(attacker, defender):
    return defender["strength"] * 0.4, attacker["strength"] * 0.5


def apply_casualties(unit, losses):
    unit["strength"] = max(0, unit["strength"] - quantity(losses))


def attack_target(attacker, defender):
    require_enemy(attacker, defender)
    a, d = calculate_battle(attacker, defender)
    apply_casualties(attacker, a)
    apply_casualties(defender, d)


def require_enemy(unit, target):
    if (unit["loc"] != target["loc"] or unit["owner"] == target["owner"]
            or unit["strength"] <= 0):
        raise ValueError("Requires an active unit and a local enemy target")


def repair_units(unit, amount):
    unit["strength"] = min(100, unit["strength"] + quantity(amount))


def resupply_units(unit, amount):
    unit["fuel"] += quantity(amount)


def repair_infrastructure(planet, amount):
    planet["infrastructure"] = min(100, planet["infrastructure"] + quantity(amount))


def begin_blockade(planet, fleet, stage=STAGES[0]):
    require_enemy(fleet, planet)
    if stage not in STAGES:
        raise ValueError(stage)
    planet["blockade"] = dict(owner=fleet["owner"], stage=stage)


def lift_blockade(planet):
    planet.pop("blockade", None)


def calculate_supply(planet, incoming):
    level = STAGES.index(planet["blockade"]["stage"]) if planet.get("blockade") else 0
    return quantity(incoming) * (1 - level / (len(STAGES) - 1))


def raid_shipping(convoy, amount):
    loss = min(convoy["cargo"], max(0, quantity(amount) - convoy.get("escort", 0)))
    convoy["cargo"] -= loss
    return loss


def escort_convoy(convoy, strength):
    convoy["escort"] = quantity(strength)


def bombard_planet(planet, fleet):
    require_enemy(fleet, planet)
    planet["infrastructure"] = max(0, planet["infrastructure"] - fleet["strength"] / 5)


def invade_planet(planet, army):
    require_enemy(army, planet)
    if army["strength"] <= planet["garrison"]:
        return False
    apply_casualties(army, planet["garrison"])
    planet.update(owner=army["owner"], garrison=0)
    lift_blockade(planet)
    return True

"""Batch recipes and a Markdown reference. Run python -m space_game.production."""
from collections import Counter
from pathlib import Path

from .resources import convert_resources

# Each entry gives the output count, direct costs and intended use.
GROUPS = {
    "Refining and fabrication": {
        "lumber": (4, dict(wood=5), "Crates, stocks and construction"),
        "iron": (2, dict(ore=4), "Castings and steel feedstock"),
        "steel": (2, dict(iron=2, coal=1), "Frames, armor and machinery"),
        "copper": (3, dict(copper_ore=4), "Conductors"),
        "aluminum": (2, dict(bauxite=3, coal=1), "Light structures"),
        "glass": (3, dict(sand=4), "Optics and displays"),
        "silicon": (2, dict(sand=3, coal=1), "Control circuits"),
        "plastic": (4, dict(oil=3), "Insulation and casings"),
        "fuel": (5, dict(oil=4), "Operating reserves"),
        "rubber": (3, dict(latex=4), "Tires and seals"),
        "fabric": (4, dict(fiber=5), "Clothing and webbing"),
        "composite": (3, dict(fiber=3, plastic=2), "Light armor and airframes"),
        "concrete": (5, dict(stone=5, sand=2), "Foundations"),
    },
    "Factory components": {
        "wire": (6, dict(copper=2, plastic=1), "Power distribution"),
        "electronics": (4, dict(silicon=2, wire=3, plastic=1), "Controllers"),
        "optics": (2, dict(glass=2, electronics=1), "Sights and sensors"),
        "machine_parts": (4, dict(steel=2, iron=1), "Gears and fittings"),
        "motor": (2, dict(machine_parts=2, wire=3, steel=1), "Electric drives"),
        "battery": (2, dict(lithium=2, wire=1, plastic=1), "Stored power"),
        "armor_plate": (3, dict(steel=4, composite=1), "Heavy protection"),
        "tools": (3, dict(steel=1, lumber=1), "Field and workshop tools"),
        "construction_kit": (1, dict(concrete=5, steel=2, lumber=3, tools=1), "Outpost construction"),
        "industrial_machinery": (1, dict(steel=5, machine_parts=4, motor=2, electronics=2), "Factory expansion"),
        "spare_parts": (5, dict(machine_parts=3, wire=2, rubber=1), "Maintenance stores"),
    },
    "Infantry and field supplies": {
        "rifle": (10, dict(steel=3, machine_parts=2, lumber=2), "Standard infantry guns"),
        "machine_gun": (2, dict(steel=3, machine_parts=3, plastic=1), "Squad support or vehicle mount"),
        "heavy_gun": (1, dict(steel=6, machine_parts=4, optics=1, motor=1), "Artillery or tank armament"),
        "ammunition": (10, dict(copper=2, iron=2, chemicals=1), "Small arms supply packs"),
        "shells": (5, dict(steel=2, chemicals=2), "Heavy gun supply packs"),
        "uniform": (10, dict(fabric=5, rubber=1), "Field clothing"),
        "body_armor": (10, dict(composite=4, fabric=2), "Personal protection"),
        "radio": (5, dict(electronics=2, battery=1, plastic=1), "Squad communications"),
        "medical_kit": (5, dict(chemicals=2, fabric=1, plastic=1), "Field treatment"),
        "rations": (10, dict(grain=4, plastic=1), "Food packs"),
        "infantry_equipment": (1, dict(rifle=10, uniform=10, body_armor=10, ammunition=10, radio=1, medical_kit=1), "One ten-person squad, including initial ammunition"),
        "support_equipment": (1, dict(machine_gun=2, ammunition=5, tools=2, radio=1), "Optional squad upgrade"),
        "power_armor": (1, dict(armor_plate=2, motor=3, battery=2, electronics=2, fabric=1), "One powered suit"),
    },
    "Motor vehicles and ground forces": {
        "tires": (4, dict(rubber=2, steel=1), "Four individual tires"),
        "chassis": (1, dict(steel=4, machine_parts=2), "Wheeled vehicle frame"),
        "tracks": (1, dict(steel=5, machine_parts=3, rubber=1), "One pair of tracks"),
        "motor_vehicle": (1, dict(chassis=1, motor=1, battery=1, tires=4, glass=1, electronics=1), "Light utility vehicle"),
        "truck": (1, dict(chassis=1, motor=2, battery=2, tires=6, glass=1, lumber=2, steel=2), "Cargo or troop transport"),
        "ambulance": (1, dict(motor_vehicle=1, medical_kit=5, radio=1, fabric=2), "Conversion consumes the base vehicle"),
        "armored_car": (1, dict(motor_vehicle=1, armor_plate=3, machine_gun=1, radio=1), "Wheeled reconnaissance"),
        "apc": (1, dict(tracks=1, armor_plate=6, motor=3, battery=3, machine_gun=1, radio=1), "Tracked squad transport"),
        "tank": (1, dict(tracks=1, armor_plate=10, motor=4, battery=4, heavy_gun=1, machine_gun=1, electronics=3, radio=1), "Heavy assault"),
        "field_artillery": (1, dict(heavy_gun=1, tires=2, machine_parts=2, steel=2), "Towed gun"),
    },
    "Shipyard modules and ordnance": {
        "airframe": (1, dict(aluminum=4, composite=3, glass=1), "Small craft structure"),
        "hull": (1, dict(steel=10, aluminum=4, armor_plate=2), "One large ship section"),
        "thruster": (1, dict(motor=2, aluminum=3, electronics=2), "Local propulsion"),
        "reactor": (1, dict(steel=6, uranium=2, electronics=4, wire=6), "Ship power"),
        "hyperdrive": (1, dict(rare_crystals=3, machine_parts=5, electronics=6, wire=4), "Independent interstellar travel"),
        "shield": (1, dict(rare_crystals=2, electronics=3, wire=4), "Defensive generator"),
        "avionics": (1, dict(optics=2, electronics=3, radio=1), "Navigation and targeting"),
        "life_support": (1, dict(motor=1, plastic=3, electronics=2, rubber=2), "Crew accommodation"),
        "cargo_bay": (1, dict(steel=4, lumber=4, motor=1), "Freight handling"),
        "hangar": (1, dict(hull=1, industrial_machinery=1, electronics=3), "Embarked craft facilities"),
        "naval_gun": (1, dict(heavy_gun=2, electronics=2, steel=4), "Ship battery"),
        "launcher": (1, dict(steel=3, electronics=2, machine_parts=2), "Ordnance rack"),
        "missile": (4, dict(aluminum=2, electronics=2, fuel=2, chemicals=1), "Expendable ordnance"),
        "torpedo": (2, dict(steel=3, electronics=2, fuel=3, chemicals=2), "Heavy expendable ordnance"),
        "interdiction_array": (1, dict(rare_crystals=6, electronics=8, wire=6), "Disrupts interstellar travel"),
    },
    "Spaceships": {
        "fighter": (1, dict(airframe=1, thruster=1, battery=2, avionics=1, machine_gun=2), "Local escort"),
        "bomber": (1, dict(airframe=2, thruster=2, battery=3, avionics=1, launcher=2), "Strike craft"),
        "gunship": (1, dict(airframe=2, thruster=2, reactor=1, avionics=1, heavy_gun=2, armor_plate=2), "Close support"),
        "landing_craft": (1, dict(airframe=3, thruster=2, reactor=1, avionics=1, cargo_bay=1, armor_plate=3), "Surface deployment"),
        "boarding_ship": (1, dict(hull=1, thruster=3, reactor=1, avionics=1, life_support=1, armor_plate=4, tools=3), "Local boarding operations"),
        "freighter": (1, dict(hull=3, thruster=2, reactor=1, avionics=1, life_support=1, hyperdrive=1, cargo_bay=6), "Bulk transport"),
        "support_ship": (1, dict(hull=4, thruster=3, reactor=2, avionics=1, life_support=2, hyperdrive=1, cargo_bay=3, industrial_machinery=2), "Mobile workshop"),
        "corvette": (1, dict(hull=2, thruster=3, reactor=1, avionics=1, life_support=1, hyperdrive=1, shield=1, naval_gun=1), "Patrol"),
        "frigate": (1, dict(hull=4, thruster=4, reactor=2, avionics=2, life_support=1, hyperdrive=1, shield=2, naval_gun=2, launcher=2), "Convoy escort"),
        "destroyer": (1, dict(hull=6, thruster=6, reactor=3, avionics=2, life_support=2, hyperdrive=1, shield=3, naval_gun=3, launcher=6), "Missile warfare"),
        "cruiser": (1, dict(hull=10, thruster=7, reactor=4, avionics=3, life_support=3, hyperdrive=2, shield=5, naval_gun=7, launcher=4), "Independent operations"),
        "interdictor": (1, dict(hull=8, thruster=5, reactor=6, avionics=4, life_support=2, hyperdrive=2, shield=4, naval_gun=2, interdiction_array=2), "Blockade support"),
        "carrier": (1, dict(hull=14, thruster=8, reactor=6, avionics=5, life_support=6, hyperdrive=3, shield=7, naval_gun=3, hangar=6), "Build its air wing separately"),
        "battleship": (1, dict(hull=20, thruster=10, reactor=8, avionics=4, life_support=5, hyperdrive=3, shield=10, naval_gun=16, launcher=8, armor_plate=30), "Line combat"),
        "dreadnought": (1, dict(hull=32, thruster=14, reactor=12, avionics=6, life_support=8, hyperdrive=4, shield=16, naval_gun=28, launcher=12, armor_plate=60, hangar=2), "Fleet flagship"),
    },
}

NATURAL = set("""
wood ore coal copper_ore bauxite sand oil latex fiber stone lithium chemicals
grain uranium rare_crystals
""".split())
RECIPES = {name: row for group in GROUPS.values() for name, row in group.items()}


def produce(players, player_id, product, batches=1):
    """Consume direct inputs only. Return False without changes on shortage."""
    if type(batches) is not int or batches < 1:
        raise ValueError("Expected a positive integer batch count")
    count, costs, _ = RECIPES[product]
    inputs = {("natural" if key in NATURAL else "industrial", key): n * batches
              for key, n in costs.items()}
    return convert_resources(players, player_id, inputs,
                             {("industrial", product): count * batches})


def raw_cost(product, units=1):
    """Pool demand before rounding up to whole batches, starting with no stock."""
    if type(units) is not int or units < 1:
        raise ValueError("Expected a positive integer unit count")
    if product not in RECIPES:
        raise KeyError(product)
    demand = Counter({product: units})
    # Recipes are ordered so that every component precedes its consumers.
    for key in reversed(RECIPES):
        if key in demand:
            size, costs, _ = RECIPES[key]
            batches = (demand.pop(key) + size - 1) // size
            demand.update({item: n * batches for item, n in costs.items()})
    if demand.keys() - NATURAL:
        raise ValueError("Unknown or out-of-order ingredient")
    return dict(sorted(demand.items()))


def amounts(items):
    return " + ".join(f"{n} {key}" for key, n in items.items())


def reference():
    lines = [
        "# Production tables", "",
        "Each row is one factory batch. Pay all direct inputs together and receive the full yield. "
        "Names match the Python stockpile keys. Quantities are provisional game units.", "",
        "**Natural stock** includes " + ", ".join(sorted(NATURAL)) + ". "
        "Here ore means iron ore and chemicals are a gathered commodity. "
        "All outputs go into industrial stock.", "",
        "Use the [raw material totals](#raw-material-totals) to plan extraction. "
        "Use the assembly tables below when buying parts or spending existing stock. "
        "Charging both costs would count the same materials twice.", "",
        "## Worked order for one truck", "",
        "Build 1 chassis, 2 motors, 2 batteries, 8 tires, 3 glass, 4 lumber and "
        "reserve 2 steel for final assembly. After assembly keep 2 tires, 2 glass "
        "and 2 lumber, plus unused upstream components. Two trucks ordered together "
        "need only three batches of tires.", "",
        "Personnel, deployment, build time, upkeep and combat effects are outside these recipes. "
        "Stock ammunition and fuel separately unless listed in the recipe. "
        "Ship roles describe intended use. A completed ship remains inventory until assigned by game logic.", "",
    ]
    for title, group in GROUPS.items():
        lines.extend([f"## {title}", "", "| Output | Yield | Direct inputs | Use |",
                      "|---|---:|---|---|"])
        for key, (size, costs, use) in group.items():
            lines.append(f"| `{key}` | {size} | {amounts(costs)} | {use} |")
        lines.append("")
    lines += ["## Raw material totals", "",
              "Each row starts with empty stores and makes one full output batch. "
              "Shared parts are pooled within the order before rounding. "
              "Separate orders may reuse surplus, so adding rows can overstate the cost.", ""]
    for title, group in GROUPS.items():
        lines += [f"### {title} from scratch", "", "| Batch | Natural inputs |", "|---|---|"]
        for key, (size, _, _) in group.items():
            lines.append(f"| {size} `{key}` | {amounts(raw_cost(key, size))} |")
        lines.append("")
    return "\n".join(lines)


if __name__ == "__main__":
    Path("PRODUCTION.md").write_text(reference(), encoding="utf-8")

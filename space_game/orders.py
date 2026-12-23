"""Validated turn orders for the command line and external planners."""
import json
from copy import deepcopy
from math import ceil

from . import encounter, combat, production, resources, state

FORMS = [
    {"action": "produce", "product": "truck", "quantity": 1},
    {"action": "gather", "resource": "ore", "quantity": 10},
    {"action": "move", "unit": "A1", "target": "LUNA"},
] + combat.FORMS


def scenario():
    game = state.new_game()
    player = resources.new_player("Federation")
    game["players"]["FED"] = player
    player["resources"]["natural"] = dict.fromkeys(sorted(production.NATURAL), 40)
    player["capacities"]["gather"] = 40
    game["routes"] = {"SOL": ["LUNA", "MARS"], "LUNA": ["SOL"],
                      "MARS": ["SOL", "CERES"], "CERES": ["MARS"]}
    game["military_units"] = {
        "A1": dict(owner="FED", loc="SOL", troops=100),
        "A2": dict(owner="FED", loc="MARS", troops=60),
    }
    player["orders"] = []
    combat.setup(game)
    return game


def manufacture(players, actor, product, quantity):
    """Make additional units, using stock for components before building more."""
    stock = players[actor]["resources"]
    needed = {product: quantity}
    batches = {}
    for item in reversed(production.RECIPES):
        remaining = needed.pop(item, 0)
        if item != product:
            remaining -= stock["industrial"].get(item, 0)
        if remaining <= 0:
            continue
        size, inputs, _ = production.RECIPES[item]
        batches[item] = ceil(remaining / size)
        for name, count in inputs.items():
            needed[name] = needed.get(name, 0) + count * batches[item]
    missing = {k: n - stock["natural"].get(k, 0) for k, n in needed.items()
               if n > stock["natural"].get(k, 0)}
    if missing:
        raise ValueError("Short by " + production.amounts(missing))
    for item, count in reversed(batches.items()):
        if not production.produce(players, actor, item, count):
            raise ValueError("Insufficient inputs for " + item)
    return batches[product] * production.RECIPES[product][0]


def validate(order):
    if isinstance(order, dict):
        for form in FORMS:
            if order.keys() == form.keys() and order["action"] == form["action"]:
                if all(type(order[k]) is type(v) for k, v in form.items()):
                    if 1 <= order.get("quantity", 1) <= 1_000_000:
                        return
    raise ValueError("Invalid order. Use a listed form and integer quantities 1–1000000.")


def plan(game, actor, orders):
    """Simulate the entire queue in isolation. The caller supplies the actor."""
    if not isinstance(orders, list) or len(orders) > 100:
        raise ValueError("Expected a list of at most 100 orders")
    future = deepcopy(game)
    players = future["players"]
    capacity = players[actor]["capacities"].get("gather", 0)
    actions = {}
    moved = set()
    results = []
    for order in orders:
        validate(order)
        action = order["action"]
        if game.get("campaign") and action in ("attack", "guard"):
            raise ValueError("Give combat orders in the battle window after arrival.")
        if "fleet" in order:
            results.append(combat.apply(future, actor, order, actions))
        elif action == "move":
            key, target = order["unit"], order["target"]
            unit = future["military_units"].get(key)
            if not unit or unit["owner"] != actor or key in moved:
                raise ValueError("Unit unavailable or already ordered")
            origin = unit["loc"]
            if target not in future["routes"].get(origin, []):
                raise ValueError(f"No direct route from {origin} to {target}")
            unit["loc"] = target
            moved.add(key)
            results.append(f"{key} ({unit['troops']} troops) {origin} -> {target}")
        elif action == "gather":
            name, n = order["resource"], order["quantity"]
            if name not in production.NATURAL or n > capacity:
                raise ValueError(f"Check resource name. Gathering capacity left: {capacity}")
            resources.extract_natural_resource(players, actor, name, n, 1)
            capacity -= n
            results.append(f"Gather {n} {name}")
        else:
            name = order["product"]
            if name not in production.RECIPES:
                raise ValueError("Unknown product " + name)
            made = manufacture(players, actor, name, order["quantity"])
            results.append(f"Produce {made} {name}")
    return future, results, actions


def preview(game, actor, orders):
    future, results, _ = plan(game, actor, orders)
    return future, results


def forecast(game, actor):
    future, results, actions = plan(game, actor, game["players"][actor]["orders"])
    if game.get("campaign"):
        future["origins"] = {k: f["loc"] for k, f in game["fleets"].items()}
        battles = encounter.contacts(future)
        results.extend("Battle on arrival at " + loc for loc in battles)
        for k, f in future["fleets"].items():
            if f["loc"] not in battles:
                for ship in f["ships"]:
                    cap = combat.STATS[ship["kind"]][1]
                    ship["shields"] = min(cap, ship["shields"] + (cap + 3)//4)
        return future, results
    for opponent in future["players"]:
        if opponent != actor:
            for order in combat.suggest(future, opponent, actions):
                validate(order)
                combat.apply(future, opponent, order, actions)
    results.extend(combat.resolve(future, actions))
    return future, results


def enqueue(game, actor, proposals):
    if not isinstance(proposals, list) or not proposals:
        raise ValueError("Supply a nonempty JSON array of orders")
    pending = game["players"][actor]["orders"] + deepcopy(proposals)
    _, results = preview(game, actor, pending)
    game["players"][actor]["orders"] = pending
    return results[-len(proposals):]


def finish(game, actor):
    future, results = forecast(game, actor)
    future["players"][actor]["orders"] = []
    if future.get("campaign"):
        encounter.complete(future)
    else:
        state.advance_turn(future)
    game.update(future)
    return results


def planner_prompt(game, actor, idea):
    """Pass this string to a model and feed its JSON array to enqueue."""
    future, _, actions = plan(game, actor, game["players"][actor]["orders"])
    moved = {o["unit"] for o in game["players"][actor]["orders"] if o["action"] == "move"}
    spent = sum(o["quantity"] for o in game["players"][actor]["orders"] if o["action"] == "gather")
    player = future["players"][actor]
    units = {key: dict(loc=u["loc"], troops=u["troops"],
                       targets=game["routes"].get(u["loc"], []))
             for key, u in future["military_units"].items()
             if u["owner"] == actor and key not in moved}
    if game.get("campaign"):
        examples = [dict(o, target="KORA") if "target" in o else o for o in FORMS
                    if o["action"] not in ("attack", "guard")]
    else:
        examples = FORMS
    return json.dumps(dict(
        instructions="Return only a JSON array of new orders using the example fields. "
        "Use exact IDs and positive integer quantities. Gather before spending. "
        "Production makes additional units in whole batches and automatically builds "
        "missing components. Recipes give [yield, inputs]. Move each available unit "
        "once to a listed target. Deploy stocked ships at yard before committing. Each fleet "
        + ("can jump one route or repair at yard. Battles open automatically on arrival. "
           "Do not issue attacks or guards here. Return [] if unclear or impossible." if game.get("campaign") else
        "can jump one route OR attack one local enemy OR guard for half damage OR repair "
        "at yard for one steel per ten missing hull rounded up. Idle fleets do not fire. "
        "Guns free, salvo uses one missile per launcher, torpedo uses half as many "
        "torpedoes rounded up. Return [] if unclear or impossible."),
        actor=actor, yard=future["yards"][actor], fleets=future["fleets"],
        committed=list(actions), tactics=combat.TACTICS,
        ship_columns="hull shields armor guns launchers defense", stats=combat.STATS,
        jumps={k: future["routes"][f["loc"]] for k, f in future["fleets"].items()
               if f["owner"] == actor and k not in actions and combat.jumps(f)},
        idea=idea, examples=examples, turn=game["turn"], stock=player["resources"],
        gather_left=player["capacities"].get("gather", 0) - spent,
        orders_left=100 - len(game["players"][actor]["orders"]), available_units=units,
        recipes={k: v[:2] for k, v in production.RECIPES.items()}),
        separators=(",", ":"))

"""Player stockpiles. Recipes use (category, name) keys."""
from math import isfinite


def quantity(value):
    if type(value) not in (int, float) or not isfinite(value) or value < 0:
        raise ValueError("Expected a finite nonnegative quantity")
    return value


def new_player(name):
    return dict(name=name, treasury=0, resources=dict(natural={}, industrial={}),
                capacities={}, statistics={})


def get_resource_amount(players, player_id, category, resource_name):
    return players[player_id]["resources"][category].get(resource_name, 0)


def set_resource_amount(players, player_id, category, resource_name, amount):
    players[player_id]["resources"][category][resource_name] = quantity(amount)
    return amount


def add_resource(players, player_id, category, resource_name, amount):
    key = players, player_id, category, resource_name
    return set_resource_amount(*key, get_resource_amount(*key) + quantity(amount))


def remove_resource(players, player_id, category, resource_name, amount):
    key = players, player_id, category, resource_name
    return set_resource_amount(*key, get_resource_amount(*key) - quantity(amount))


def transfer_resource(players, sender_id, receiver_id, category, resource_name, amount):
    source = players, sender_id, category, resource_name
    dest = players, receiver_id, category, resource_name
    if sender_id == receiver_id or get_resource_amount(*source) < quantity(amount):
        return False
    new_balance = quantity(get_resource_amount(*dest) + amount)
    remove_resource(*source, amount)
    set_resource_amount(*dest, new_balance)
    return True


def convert_resources(players, player_id, input_resources, output_resources,
                      production_multiplier=1.0):
    quantity(production_multiplier)
    changes = {}
    for key, cost in input_resources.items():
        remaining = get_resource_amount(players, player_id, *key) - quantity(cost)
        if remaining < 0:
            return False
        changes[key] = remaining
    for key, output in output_resources.items():
        current = changes.get(key, get_resource_amount(players, player_id, *key))
        changes[key] = quantity(current + quantity(output) * production_multiplier)
    for key, amount in changes.items():
        set_resource_amount(players, player_id, *key, amount)
    return True


def produce_industrial_resource(players, player_id, industrial_resource, output_amount,
                                required_natural_resources=None,
                                required_industrial_resources=None,
                                production_multiplier=1.0):
    costs = {(group, name): amount
             for group, items in (("natural", required_natural_resources),
                                  ("industrial", required_industrial_resources))
             for name, amount in (items or {}).items()}
    return convert_resources(players, player_id, costs,
                             {("industrial", industrial_resource): output_amount},
                             production_multiplier)


def extract_natural_resource(players, player_id, resource_name, base_amount,
                             extraction_multiplier=1.0):
    amount = quantity(base_amount) * quantity(extraction_multiplier)
    add_resource(players, player_id, "natural", resource_name, amount)
    return amount

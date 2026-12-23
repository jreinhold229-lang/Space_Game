"""Run with python -m space_game."""
import json
import re

from . import combat, orders, production

HELP = """stock | recipes [product] | units | queue | preview
gather ore 10 | produce truck 1 | move A1 LUNA
fleets | jump F1 MARS | attack F1 R1 [guns|salvo|torpedo]
guard F1 | repair F1 | deploy F1 corvette | suggest | auto | history
cancel NUMBER | clear | end | help | quit
plan build 1 truck and move A1 to Mars
idea TEXT prints a prompt for an external AI. Paste its one-line JSON with:
submit [{"action":"produce","product":"truck","quantity":1}]
Orders run in sequence, then both sides fire at end. Idle fleets hold fire. Quitting discards the session."""


def stock(player):
    return "\n".join(f"{kind}: {production.amounts(items) or '-'}"
                     for kind, items in player["resources"].items())


def naval_order(words):
    verb, *args = words
    verb = verb.lower()
    if verb in ("guard", "repair") and len(args) == 1:
        return dict(action=verb, fleet=args[0].upper())
    if verb == "deploy" and len(args) == 2:
        return dict(action=verb, fleet=args[0].upper(), product=args[1].lower())
    if verb == "jump" and len(args) == 2:
        return dict(action=verb, fleet=args[0].upper(), target=args[1].upper())
    if verb == "attack" and len(args) in (2, 3):
        return dict(action=verb, fleet=args[0].upper(), target=args[1].upper(),
                    tactic=args[2].lower() if len(args) == 3 else "guns")
    raise ValueError("Check fleet syntax with help")


def parse_plan(text):
    """Small offline grammar. Reject the whole plan if any clause is ambiguous."""
    proposals = []
    for clause in re.split(r"\s+and\s+|[,;]", text.lower().strip().rstrip(".")):
        clause = clause.strip()
        move = re.fullmatch(r"(?:move|send) (\w+) to (\w+)", clause)
        make = re.fullmatch(r"(build|make|produce|gather|mine) (\d+) ([\w ]+)", clause)
        if clause.startswith(("attack ", "jump ", "repair ", "guard ", "deploy ")):
            proposals.append(naval_order(clause.replace(" to ", " ").replace(" with ", " ").split()))
        elif move:
            unit, target = move.groups()
            proposals.append(dict(action="move", unit=unit.upper(), target=target.upper()))
        elif make:
            verb, count, item = make.groups()
            name = "_".join(item.split())
            if verb in ("gather", "mine"):
                proposals.append(dict(action="gather", resource=name, quantity=int(count)))
            else:
                if name not in production.RECIPES:
                    name = name.removesuffix("s")
                proposals.append(dict(action="produce", product=name, quantity=int(count)))
        else:
            raise ValueError("Try plan build 1 truck and move A1 to Mars, or use idea")
    return proposals


def command(game, line, actor="FED"):
    player = game["players"][actor]
    pending = player["orders"]
    words = line.split()
    if not words:
        return ""
    verb = words[0].lower()
    args = words[1:]
    if verb in ("attack", "jump", "repair", "deploy", "guard"):
        return "Queued: " + orders.enqueue(game, actor, [naval_order(words)])[0]
    if verb in ("fleets", "suggest", "auto") and not args:
        future, _, actions = orders.plan(game, actor, pending)
        if verb == "fleets":
            return combat.describe(future) + "\nCommitted: " + (", ".join(actions) or "none")
        proposals = combat.suggest(future, actor, actions)
        if verb == "suggest":
            return json.dumps(proposals)
        if not proposals:
            return "No available attacks"
        return "Queued: " + ", ".join(orders.enqueue(game, actor, proposals))
    if verb == "history" and not args:
        return "\n".join(f"Turn {e['turn']} | " + " / ".join(e["report"])
                         for e in game["event_log"] if e["type"] == "battle") or "No battles"
    if verb == "plan" and args:
        proposals = parse_plan(" ".join(args))
        return "Queued: " + ", ".join(orders.enqueue(game, actor, proposals))
    if verb == "idea" and args:
        return orders.planner_prompt(game, actor, line.split(None, 1)[1])
    if verb == "submit" and args:
        try:
            proposals = json.loads(line.split(None, 1)[1])
        except RecursionError:
            raise ValueError("JSON nested too deeply") from None
        return "Queued: " + ", ".join(orders.enqueue(game, actor, proposals))
    if verb in ("gather", "produce", "move") and len(args) == 2:
        name, value = args
        if verb == "move":
            order = dict(action=verb, unit=name.upper(), target=value.upper())
        else:
            field = "resource" if verb == "gather" else "product"
            order = {"action": verb, field: name.lower(), "quantity": int(value)}
        return "Queued: " + orders.enqueue(game, actor, [order])[0]
    if verb == "recipes" and len(args) <= 1:
        if not args:
            return " ".join(production.RECIPES)
        name = args[0].lower()
        if name not in production.RECIPES:
            raise ValueError("Unknown product")
        size, costs, use = production.RECIPES[name]
        return f"{size} {name} requires {production.amounts(costs)}. {use}"
    if verb == "cancel" and len(args) == 1:
        index = int(args[0]) - 1
        if not 0 <= index < len(pending):
            raise ValueError("Check the order number with queue")
        updated = pending[:index] + pending[index+1:]
        orders.preview(game, actor, updated)
        player["orders"] = updated
        return "Cancelled"
    if args:
        raise ValueError("Check syntax with help")
    if verb == "clear":
        pending.clear()
        return "Queue cleared"
    if verb == "stock":
        return stock(player)
    if verb == "units":
        return "\n".join(f"{key} ({u['troops']} troops) at {u['loc']} -> "
                         + ", ".join(game["routes"][u["loc"]])
                         for key, u in game["military_units"].items()
                         if u["owner"] == actor)
    if verb in ("queue", "preview"):
        if verb == "preview":
            future, results = orders.forecast(game, actor)
            return "\n".join(results + [combat.describe(future), "Projected stock", stock(future["players"][actor])])
        future, results = orders.preview(game, actor, pending)
        report = "\n".join(f"{i}. {r}" for i, r in enumerate(results, 1))
        return report or "Queue empty"
    if verb == "end":
        results = orders.finish(game, actor)
        if game.get("campaign") and any(r.startswith("Battle on arrival") for r in results):
            return "\n".join(results)
        return "\n".join(results + [f"Turn {game['turn']}"])
    if verb == "help":
        return HELP
    raise ValueError("Unknown command or missing arguments. Type help.")


def main():
    game = orders.scenario()
    print("Federation | 40 gathering points per turn | one hop per unit")
    print(HELP)
    while True:
        try:
            line = input(f"T{game['turn']}> ").strip()
            if line.lower() in ("quit", "exit"):
                return
            if line:
                print(command(game, line))
        except ValueError as error:
            print("Rejected:", error)
        except (EOFError, KeyboardInterrupt):
            print()
            return


if __name__ == "__main__":
    main()

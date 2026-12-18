import json
from pathlib import Path
from typing import Any
from .politics import process_loan, determine_dependency_stage, determine_unit_status

VALID_ACTIONS = {"MOVE", "ATTACK", "DEFEND", "PASS"}


def validate_ai_action(response: dict[str, Any], valid_targets: set[str]) -> bool:
    if not isinstance(response, dict):
        return False
    action, target = response.get("action"), response.get("target")
    if not isinstance(action, str) or action not in VALID_ACTIONS:
        return False
    if action in ("MOVE", "ATTACK"):
        return isinstance(target, str) and target in valid_targets
    return target is None


def new_game():
    return dict(turn=1, players={}, company={}, regions={}, states={}, factions={},
                military_units={}, fleets={}, trade_routes=[], loans=[], treaties=[],
                concessions=[], characters={}, event_log=[], active_crises=[])


def ai_context(state, player_id, valid_targets):
    """Only include own holdings and caller-approved target IDs."""
    return json.dumps(dict(turn=state["turn"], player=state["players"][player_id],
                           actions=sorted(VALID_ACTIONS), targets=sorted(valid_targets)),
                      separators=(",", ":"))


def process_turn(state):
    for loan in state["loans"]:
        debtor = state["players"][loan["debtor"]]
        creditor = state["players"][loan["creditor"]]
        defaulted = loan.get("claim_created")
        payment = process_loan(loan, debtor["treasury"])
        debtor["treasury"] -= payment
        creditor["treasury"] += payment
        if not defaulted and loan.get("claim_created"):
            state["event_log"].append(dict(type="default", turn=state["turn"],
                                           actor=loan["debtor"], creditor=loan["creditor"]))
    for region in state["regions"].values():
        region["dependency"] = determine_dependency_stage(region)
    for unit in state["military_units"].values():
        if "allegiance" in unit:
            unit["status"] = determine_unit_status(unit)
    state["turn"] += 1


advance_turn = process_turn


def save_game(state, path):
    Path(path).write_text(json.dumps(state, indent=2, allow_nan=False), encoding="utf8")


def load_game(path):
    return json.loads(Path(path).read_text(encoding="utf8"))

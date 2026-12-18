"""Regional politics. All ratings are percentages."""
import random

DEPENDENCY_STAGES = ("Independent", "Trade partner", "Dependent", "Protectorate", "Controlled")
CONCESSION_EFFECTS = {"troop_basing": {"company_support": 10},
                      "fortification_rights": {"army_support": 10},
                      "customs_collection": {"trade_share": 20}}
ACTIONS = {"offer_loan": (100, None), "bribe_minister": (25, None),
           "station_protection_force": (50, "troop_basing")}


def new_region():
    return dict(company_control=dict(trade_share=0, company_support=0, army_support=0),
                local_conditions=dict(stability=60, ruler_strength=50),
                factions=dict(army=dict(power=40), elites=dict(support=20),
                              ruler=dict(support=50)), concessions=[], hidden_state={})


def calculate_political_influence(region):
    control = region["company_control"]
    return (control["trade_share"] + control["company_support"]
            + region["factions"]["elites"]["support"]) / 3


def determine_dependency_stage(region):
    return DEPENDENCY_STAGES[min(4, int(calculate_political_influence(region) // 20))]


def grant_concession(region, name):
    if name in region["concessions"]:
        return False
    for key, delta in CONCESSION_EFFECTS[name].items():
        control = region["company_control"]
        control[key] = min(100, control[key] + delta)
    region["concessions"].append(name)
    return True


def can_perform_action(player, region, action):
    if action not in ACTIONS:
        return False
    cost, right = ACTIONS[action]
    return player["treasury"] >= cost and (right is None or right in region["concessions"])


def loan_default_effect(loan):
    loan.update(claim_created=True, available_demand=loan["default_concession"])


def process_loan(loan, debtor_treasury):
    """Return the payment to transfer. Default freezes further payments."""
    if loan.get("claim_created") or loan["principal"] <= 0:
        return 0
    balance = loan["principal"] * (1 + loan["interest_rate"])
    due = min(balance, loan["payment_due"])
    paid = due if debtor_treasury >= due else 0
    loan["principal"] = balance - paid
    loan["missed_payments"] = 0 if paid else loan["missed_payments"] + 1
    if loan["missed_payments"] >= 2:
        loan_default_effect(loan)
    return paid


def calculate_unit_loyalty(unit):
    return (unit["pay"] + unit["morale"] + unit["allegiance"]) / 3


def determine_unit_status(unit):
    score = calculate_unit_loyalty(unit)
    return "loyal" if score >= 60 else "wavering" if score >= 30 else "mutinous"


def estimate_hidden_value(value, intelligence, rng=random):
    error = max(0, 100 - intelligence)
    return max(0, min(100, value + rng.uniform(-error, error)))


def has_broken_promise(event_log, actor):
    return any(e.get("actor") == actor and e["type"] == "broken_promise" for e in event_log)


def check_coup_trigger(region):
    factions = region["factions"]
    return (factions["army"]["power"] + region["company_control"]["company_support"]
            > factions["ruler"]["support"] + region["local_conditions"]["stability"])


def check_protectorate_offer(region):
    return calculate_political_influence(region) >= 60 and "troop_basing" in region["concessions"]


def calculate_coup_success_chance(region):
    local = region["local_conditions"]
    score = (0.30 * region["company_control"]["army_support"]
             + 0.20 * region["factions"]["elites"]["support"]
             + 0.25 * calculate_political_influence(region)
             - 0.15 * local["ruler_strength"] - 0.10 * local["stability"])
    return max(0, min(100, score))


def resolve_coup(region, rng=random):
    if not check_coup_trigger(region):
        return False
    success = rng.uniform(0, 100) < calculate_coup_success_chance(region)
    region["local_conditions"]["stability"] = 35 if success else 55
    if success:
        region["government"] = "military"
        region["factions"]["ruler"]["support"] = 80
    return success

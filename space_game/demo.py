from . import resources, state, fleets, politics

game = state.new_game()
players = game["players"]
players["FED"] = resources.new_player("Federation")
players["CO"] = resources.new_player("Company")
game["regions"]["SOL"] = politics.new_region()
resources.extract_natural_resource(players, "FED", "ore", 12)
resources.produce_industrial_resource(players, "FED", "steel", 4, {"ore": 8})
resources.transfer_resource(players, "FED", "CO", "industrial", "steel", 1)
planet = dict(owner="CO", loc="SOL", infrastructure=100, garrison=30)
fleet = dict(owner="FED", loc="SOL", strength=75, fuel=10)
game["fleets"]["F1"] = fleet
fleets.begin_blockade(planet, fleet, "Partial Blockade")
print("Supply delivered:", fleets.calculate_supply(planet, 70))
state.advance_turn(game)
print(state.ai_context(game, "FED", {"SOL"}))

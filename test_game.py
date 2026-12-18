import tempfile
import unittest
from pathlib import Path
from space_game import state, resources as r, politics as p, fleets as f, inventory


class GameTests(unittest.TestCase):
    def setUp(self):
        self.game = state.new_game()
        self.players = self.game["players"]
        self.players.update(A=r.new_player("Alpha"), B=r.new_player("Beta"))
        r.extract_natural_resource(self.players, "A", "ore", 5, 2)

    def test_transaction(self):
        self.assertFalse(r.produce_industrial_resource(self.players, "A", "steel", 5,
                                                       {"ore": 8, "coal": 1}))
        self.assertEqual(r.get_resource_amount(self.players, "A", "natural", "ore"), 10)
        self.assertTrue(r.produce_industrial_resource(self.players, "A", "steel", 5,
                                                      {"ore": 8}, production_multiplier=2))
        self.assertTrue(r.transfer_resource(self.players, "A", "B", "industrial", "steel", 6))
        self.assertEqual(r.get_resource_amount(self.players, "A", "industrial", "steel"), 4)

    def test_invalid_transfer(self):
        for amount in (-1, float("nan")):
            with self.assertRaises(ValueError):
                r.transfer_resource(self.players, "A", "B", "natural", "ore", amount)
        self.assertFalse(r.transfer_resource(self.players, "A", "B", "natural", "ore", 11))
        self.assertEqual(r.get_resource_amount(self.players, "A", "natural", "ore"), 10)

    def test_default_once(self):
        self.players["A"]["treasury"] = 10
        self.game["loans"].append(dict(debtor="A", creditor="B", principal=50,
            interest_rate=0, payment_due=10, missed_payments=0,
            collateral="dock", default_concession="troop_basing"))
        for _ in range(4):
            state.process_turn(self.game)
        self.assertEqual(self.players["B"]["treasury"], 10)
        self.assertEqual(len(self.game["event_log"]), 1)

    def test_ai(self):
        for invalid in (None, {}, {"action": []}, {"action": "MOVE", "target": []},
                        {"action": "PASS", "target": "SOL"}, {"action": "ATTACK"}):
            self.assertFalse(state.validate_ai_action(invalid, {"SOL"}))
        self.assertTrue(state.validate_ai_action({"action": "MOVE", "target": "SOL"}, {"SOL"}))
        self.assertNotIn("Beta", state.ai_context(self.game, "A", set()))

    def test_save(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "game.json"
            state.save_game(self.game, path)
            self.assertEqual(self.game, state.load_game(path))

    def test_politics(self):
        region = p.new_region()
        self.assertTrue(p.grant_concession(region, "troop_basing"))
        self.assertFalse(p.grant_concession(region, "troop_basing"))
        self.assertFalse(p.check_coup_trigger(region))
        self.assertTrue(p.can_perform_action({"treasury": 50}, region, "station_protection_force"))

    def test_blockade(self):
        planet = dict(owner="B", loc="SOL", garrison=5)
        unit = dict(owner="A", loc="X", fuel=1, strength=20)
        self.assertTrue(f.move_fleet(unit, "SOL"))
        self.assertFalse(f.move_fleet(unit, "X"))
        f.begin_blockade(planet, unit, f.STAGES[-1])
        self.assertEqual(f.calculate_supply(planet, 50), 0)
        self.assertEqual(planet["owner"], "B")
        self.assertTrue(f.invade_planet(planet, unit))
        self.assertEqual(f.calculate_supply(planet, 50), 50)

    def test_inventory(self):
        inv = inventory.ResourceInventory()
        iron = inventory.ResourceType.IRON
        inv.add(iron, 4)
        inv.remove(iron, 3)
        self.assertEqual(inv.get(iron), 1)

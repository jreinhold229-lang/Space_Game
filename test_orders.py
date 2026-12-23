import json
import unittest
from copy import deepcopy

from space_game import orders, production
from space_game.__main__ import command


class TestOrders(unittest.TestCase):
    def setUp(self):
        self.game = orders.scenario()

    def test_plan_and_turn(self):
        command(self.game, "plan gather 20 ore and build 2 trucks and move A1 to Mars")
        before = deepcopy(self.game)
        self.assertIn("2 truck", command(self.game, "preview"))
        self.assertEqual(before, self.game)
        command(self.game, "end")
        self.assertEqual(self.game["military_units"]["A1"]["loc"], "MARS")
        self.assertEqual(self.game["turn"], 2)
        self.assertEqual(command(self.game, "queue"), "Queue empty")
        self.assertEqual(self.game["players"]["FED"]["resources"]["industrial"]["truck"], 2)
        command(self.game, "move A1 CERES")
        command(self.game, "gather coal 40")

    def test_all_recipes(self):
        for product in production.RECIPES:
            with self.subTest(product=product):
                game = orders.scenario()
                stock = game["players"]["FED"]["resources"]
                stock["natural"] = production.raw_cost(product, 3)
                command(game, f"produce {product} 3")
                command(game, "end")
                result = game["players"]["FED"]["resources"]
                self.assertFalse(any(result["natural"].values()))
                self.assertGreaterEqual(result["industrial"][product], 3)

    def test_existing_components_and_rounding(self):
        command(self.game, "produce iron 1")
        command(self.game, "produce steel 1")
        command(self.game, "end")
        stock = self.game["players"]["FED"]["resources"]
        self.assertEqual(stock["natural"]["ore"], 36)
        self.assertEqual(stock["industrial"]["steel"], 2)
        self.assertEqual(stock["industrial"]["iron"], 0)

    def test_rejections_are_atomic(self):
        self.game["military_units"]["A2"]["owner"] = "CO"
        command(self.game, "gather coal 20")
        before = deepcopy(self.game)
        for line in ("move A2 SOL", "move A1 CERES", "gather ore 21",
                     "plan build 1 truck and move A1 to Luna and move A1 to Sol",
                     "plan gather 3 ore and dance", "produce truck 10", "submit [",
                     'submit [{"action":"produce","product":"iron","quantity":true}]',
                     'submit [{"action":"move","unit":"A1","target":"MARS","owner":"CO"}]',
                     'submit [{"action":"move","unit":"A1","target":"MARS"},{}]'):
            with self.subTest(line=line), self.assertRaises(ValueError):
                command(self.game, line)
            self.assertEqual(before, self.game)

    def test_cancel_dependency(self):
        command(self.game, "gather ore 20")
        command(self.game, "produce truck 2")
        with self.assertRaises(ValueError):
            command(self.game, "cancel 1")
        command(self.game, "cancel 2")
        command(self.game, "clear")
        self.assertEqual(command(self.game, "queue"), "Queue empty")

    def test_ai_context_and_submission(self):
        command(self.game, 'submit [{"action":"move","unit":"A1","target":"MARS"}]')
        command(self.game, "gather ore 10")
        self.game["military_units"]["A2"]["owner"] = "CO"
        prompt = json.loads(command(self.game, "idea reinforce Mars"))
        self.assertEqual(prompt["available_units"], {})
        self.assertEqual(prompt["stock"]["natural"]["ore"], 50)
        self.assertEqual(prompt["gather_left"], 30)
        self.assertEqual(prompt["orders_left"], 98)

import json
import unittest
from copy import deepcopy

from space_game import combat, orders, production
from space_game.__main__ import command


class Battles(unittest.TestCase):
    def setUp(self):
        self.game = orders.scenario()
        self.f = self.game["fleets"]
        self.stock = self.game["players"]["FED"]["resources"]

    def test_all_ship_classes(self):
        self.assertEqual(set(combat.STATS), set(production.GROUPS["Spaceships"]))
        for k in combat.STATS:
            self.assertEqual(combat.ship(k)["hull"], combat.STATS[k][0])

    def test_preview_matches_end_and_ai(self):
        g = self.game
        command(g, "plan jump F1 to Mars and jump F2 to Mars")
        command(g, "end")
        suggestion = command(g, "suggest")
        self.assertEqual(len(json.loads(suggestion)), 2)
        command(g, "submit " + suggestion)
        before = deepcopy(g)
        expected, log = orders.forecast(g, "FED")
        self.assertIn(combat.describe(expected), command(g, "preview"))
        self.assertEqual(g, before)
        self.assertEqual(orders.finish(g, "FED"), log)
        self.assertEqual(g["fleets"], expected["fleets"])
        self.assertIn("R1 ->", command(g, "history"))
        self.assertEqual(json.loads(json.dumps(g)), g)

    def test_simultaneous_kills(self):
        self.f["F1"] = combat.fleet("FED", "MARS", "fighter")
        self.f["R1"] = combat.fleet("RAID", "MARS", "fighter")
        for key in ["F1", "R1"]:
            self.f[key]["ships"][0]["hull"] = 2
        command(self.game, "attack F1 R1")
        report = command(self.game, "end")
        for key in ["F1", "R1"]:
            self.assertIn(key + " destroyed", report)
            self.assertFalse(self.game["fleets"][key]["ships"])

    def test_atomic_invalid(self):
        for line in ["jump R1 SOL", "attack F1 F2", "attack F1 R1",
                     "jump F2 CERES", "plan jump F1 to Mars and attack F1 R1",
                     "deploy F1 truck", "deploy F1 cruiser", "guard R1",
                     'submit [{"action":"guard","fleet":"F1","damage":99}]']:
            before = deepcopy(self.game)
            with self.subTest(line=line), self.assertRaises(ValueError):
                command(self.game, line)
            self.assertEqual(before, self.game)

    def test_repair_recharge_deploy(self):
        self.stock["natural"] = production.raw_cost("corvette", 1)
        self.stock["industrial"]["steel"] = 2
        self.f["F1"]["ships"][0].update(hull=5, shields=0)
        command(self.game, "repair F1")
        command(self.game, "plan build 1 corvette and deploy F2 corvette")
        command(self.game, "end")
        self.assertEqual(self.game["fleets"]["F1"]["ships"][0],
                         dict(kind="corvette", hull=16, shields=2))
        self.assertEqual(len(self.game["fleets"]["F2"]["ships"]), 2)
        self.assertEqual(self.game["players"]["FED"]["resources"]["industrial"]["corvette"], 0)

    def test_guard(self):
        self.f["F2"]["loc"] = "MARS"
        command(self.game, "guard F2")
        command(self.game, "end")
        self.assertEqual(self.game["fleets"]["F2"]["ships"][0]["hull"], 28)

    def test_shared_ammo_and_interception(self):
        self.f["F2"]["loc"] = "MARS"
        self.stock["industrial"]["torpedo"] = 0
        self.assertEqual(json.loads(command(self.game, "suggest"))[0]["tactic"], "guns")
        self.f["F1"]["loc"] = "MARS"
        self.stock["industrial"]["missile"] = 6
        command(self.game, "attack F1 R1 salvo")
        with self.assertRaises(ValueError):
            command(self.game, "attack F2 R1 salvo")
        prompt = json.loads(command(self.game, "idea attack"))
        self.assertEqual(prompt["committed"], ["F1"])
        self.assertEqual(prompt["stock"]["industrial"]["missile"], 0)
        self.assertEqual(self.stock["industrial"]["missile"], 6)

    def test_local_craft(self):
        self.f["F1"]["ships"].append(combat.ship("fighter"))
        with self.assertRaises(ValueError):
            command(self.game, "jump F1 MARS")
        self.f["F1"]["ships"].append(combat.ship("carrier"))
        command(self.game, "jump F1 MARS")

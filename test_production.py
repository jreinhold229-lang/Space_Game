from pathlib import Path
import unittest

from space_game import production as p, resources, fleets


class ProductionTests(unittest.TestCase):
    def test_catalog(self):
        known = p.NATURAL.copy()
        for group in p.GROUPS.values():
            for key, (size, costs, _) in group.items():
                self.assertNotIn(key, known)
                self.assertTrue(costs and costs.keys() <= known)
                for amount in [size, *costs.values()]:
                    self.assertTrue(type(amount) is int and amount > 0)
                known.add(key)
        self.assertEqual(set(p.GROUPS["Spaceships"]),
                         {s.lower().replace(" ", "_") for s in fleets.SHIP_TYPES})
        self.assertEqual(Path("PRODUCTION.md").read_text(encoding="utf-8"), p.reference())

    def test_every_order_from_raw_stock(self):
        for product in p.RECIPES:
            with self.subTest(product=product):
                players = {"A": resources.new_player("Alpha")}
                stock = players["A"]["resources"]
                stock["natural"].update(p.raw_cost(product))

                def supply(item, needed):
                    if item in p.NATURAL:
                        return
                    while stock["industrial"].get(item, 0) < needed:
                        costs = p.RECIPES[item][1]
                        for part in reversed(p.RECIPES):
                            if part in costs:
                                supply(part, costs[part])
                        self.assertTrue(p.produce(players, "A", item))

                supply(product, 1)
                self.assertFalse(any(stock["natural"].values()))

    def test_batches_and_shortages(self):
        players = {"A": resources.new_player("Alpha")}
        stock = players["A"]["resources"]
        stock["industrial"]["iron"] = 4
        self.assertFalse(p.produce(players, "A", "steel", 2))
        self.assertEqual(stock["industrial"], {"iron": 4})
        stock["natural"]["coal"] = 2
        self.assertTrue(p.produce(players, "A", "steel", 2))
        self.assertEqual(stock["industrial"], {"iron": 0, "steel": 4})
        self.assertEqual(p.raw_cost("steel", 3), {"ore": 8, "coal": 2})
        for value in [0, -1, 1.5, True]:
            with self.assertRaises(ValueError):
                p.produce(players, "A", "steel", value)

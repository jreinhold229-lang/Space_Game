"""Board geometry and command flow tests, including a display-free controller test."""
import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from space_game import planets, orders
from space_game.__main__ import command


class BoardTests(unittest.TestCase):
    def test_topology(self):
        game = planets.scenario()
        routes = game["routes"]
        self.assertEqual(len(routes), 40)
        self.assertEqual(sum(map(len, routes.values())), 110)
        self.assertIn("KORA",routes["ASTER"])
        for origin, targets in routes.items():
            for target in targets:
                self.assertIn(origin, routes[target])
                g = planets.scenario()
                g["fleets"]["F1"]["loc"] = origin
                command(g, "jump F1 " + target)

    def test_canvas_geometry(self):
        for w, h in [(560, 410), (830, 645), (1280, 920)]:
            canvas = MagicMock()
            canvas.winfo_width.return_value = w
            canvas.winfo_height.return_value = h
            game = planets.scenario()
            planets.draw(canvas, game, "KORA", "F1", planets.reachable(game, "F1", {}))
            canvas.create_polygon.assert_not_called()
            for name, (x, y) in planets.layout(w,h).items():
                self.assertEqual(planets.hit(w,h,x,y),name)
            self.assertIsNone(planets.hit(w,h,1,1))

    def test_queued_routes(self):
        g = planets.scenario()
        self.assertNotIn("LYRA", planets.reachable(g, "F1", {}))
        command(g, "jump F1 KORA")
        future, _, actions = orders.plan(g, "FED", g["players"]["FED"]["orders"])
        self.assertFalse(planets.reachable(future, "F1", actions))
        self.assertEqual(g["fleets"]["F1"]["loc"], "ASTER")
        command(g, "end")
        self.assertIn("LYRA", planets.reachable(g, "F1", {}))

    def test_controller(self):
        try:
            from space_game import gui
        except ImportError as exc:
            self.skipTest(str(exc))
        with patch.object(gui, "tk"), patch.object(gui, "ttk"), patch.object(gui, "ScrolledText"):
            root = MagicMock()
            root.winfo_screenwidth.return_value = 1280
            root.winfo_screenheight.return_value = 900
            gui.tk.Canvas.return_value.winfo_width.return_value = 800
            gui.tk.Canvas.return_value.winfo_height.return_value = 600
            deck = gui.CommandDeck(root)
            deck.canvas.winfo_width.return_value = 800
            deck.canvas.winfo_height.return_value = 600
            x, y = planets.layout(800, 600)["ARGO"]
            deck.click(SimpleNamespace(x=x, y=y))
            self.assertEqual(deck.selected, "ARGO")
            deck.switch("Army")
            self.assertTrue(deck.run("move A1 ARGO"))
            deck.switch("Industry")
            self.assertTrue(deck.run("produce steel 1"))
            deck.switch("Fleet")
            self.assertFalse(deck.run("jump F1 LYRA"))
            self.assertTrue(deck.run("jump F1 KORA"))
            deck.choose("F2")
            self.assertTrue(deck.run("jump F2 KORA"))
            def resolve(root, battle):
                while not battle.outcome:
                    battle.resolve(True)
            with patch.object(gui,"BattleWindow",side_effect=resolve) as window:
                self.assertTrue(deck.run("preview"))
                window.assert_not_called()
                self.assertTrue(deck.run("end"))
                window.assert_called_once()
            self.assertEqual(deck.game["turn"], 2)
            self.assertFalse(deck.game["fleets"]["R1"]["ships"])
            self.assertTrue(deck.game["fleets"]["F2"]["ships"])
            self.assertEqual(deck.game["military_units"]["A1"]["loc"], "ARGO")

    def test_real_tk_when_available(self):
        try:
            import tkinter as tk
            from space_game.gui import CommandDeck
        except ImportError as exc:
            self.skipTest(str(exc))
        try:
            root = tk.Tk()
        except tk.TclError as exc:
            self.skipTest(str(exc))
        try:
            deck = CommandDeck(root)
            root.update()
            self.assertGreater(deck.canvas.winfo_width(), 100)
            for mode in ["Army", "Industry", "Fleet"]:
                deck.switch(mode)
                root.update()
            self.assertTrue(deck.run("jump F1 ARGO"))
            self.assertTrue(deck.run("end"))
        finally:
            root.destroy()

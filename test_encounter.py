from copy import deepcopy
import unittest

from space_game import encounter, planets
from space_game.__main__ import command


class Encounters(unittest.TestCase):
    def setUp(self):
        self.game = planets.scenario()

    def arrive(self):
        command(self.game, "jump F1 KORA")
        before = deepcopy(self.game)
        self.assertIn("Battle on arrival", command(self.game,"preview"))
        self.assertEqual(before, self.game)
        command(self.game, "end")
        self.assertEqual(self.game["event_log"], [])
        self.assertEqual(self.game["turn"], 1)
        self.assertEqual(encounter.contacts(self.game), ["KORA"])
        return encounter.Battle(self.game,"KORA")

    def test_peaceful(self):
        command(self.game,"jump F1 ARGO")
        command(self.game,"end")
        self.assertEqual(encounter.contacts(self.game), [])
        self.assertEqual(self.game["turn"], 2)

    def test_retreat_and_range(self):
        b = self.arrive()
        self.assertEqual(len(encounter.CELLS),37)
        with self.assertRaises(ValueError):
            b.order("F1","R1","guns")
        b.move("F1",(-1,0))
        with self.assertRaises(ValueError):
            b.move("F1",(0,0))
        b.resolve()
        b.order("F1","R1","salvo")
        b.retreat()
        self.assertEqual(self.game["players"]["FED"]["resources"]["industrial"]["missile"],12)
        self.assertEqual(self.game["fleets"]["F1"]["loc"],"ASTER")
        encounter.complete(self.game)
        self.assertEqual(self.game["turn"],2)

    def test_manual(self):
        b = self.arrive()
        b.resolve(True)
        b.order("F1","R1","salvo")
        with self.assertRaises(ValueError):
            b.order("F1","R1","guns")
        b.resolve()
        self.assertIn("KORA round 2",command(self.game,"history"))
        self.assertEqual(self.game["players"]["FED"]["resources"]["industrial"]["missile"],6)

    def test_multiple(self):
        self.game["fleets"]["F2"]["loc"]="BRASS"
        command(self.game,"plan jump F1 to Kora and jump F2 to Lyra")
        command(self.game,"end")
        self.assertEqual(encounter.contacts(self.game),["KORA","LYRA"])
        for loc in ("KORA","LYRA"):
            self.assertEqual(self.game["turn"],1)
            b = encounter.Battle(self.game,loc)
            while not b.outcome:
                b.resolve(True)
            encounter.complete(self.game)
        self.assertEqual(self.game["turn"],2)

    def test_tactical_controls(self):
        from types import SimpleNamespace
        from unittest.mock import MagicMock, patch
        try:
            from space_game import battle_gui as ui
        except ImportError as exc:
            self.skipTest(str(exc))
        with patch.object(ui,"tk"), patch.object(ui,"ScrolledText"):
            canvas = ui.tk.Canvas.return_value
            canvas.winfo_width.return_value = 600
            canvas.winfo_height.return_value = 560
            b = self.arrive()
            window = ui.BattleWindow(MagicMock(), b)
            self.assertEqual(canvas.create_polygon.call_count,37)
            x,y = ui.centers(600,560)[1][-1,0]
            window.click(SimpleNamespace(x=x,y=y))
            self.assertEqual(b.pos["F1"],(-1,0))
            window.act("Guard")
            window.act("Resolve round")
            window.act("Salvo")
            self.assertIn("F1",b.used)
            while not b.outcome:
                window.act("AI round")
            window.close()
            window.win.destroy.assert_called_once()

import os, time, unittest
os.environ.setdefault("SDL_VIDEODRIVER","dummy"); os.environ.setdefault("SDL_AUDIODRIVER","dummy")
import main, pathlib, tempfile
main.SAVE=pathlib.Path(tempfile.mkdtemp())/"save.json"     # tests never touch real saves

class Aids(unittest.TestCase):
    def test_autosave_continue_and_confirm(self):
        app=main.App(); app.vs_ai=False; app.level="Hard"; app.store(""); app.new(); app.go("play"); app.draw()
        app.game.make_move("e2e3"); app.autosave()
        other=main.App(); other.resume(); self.assertEqual(other.game.moves_played(),["e2e3"])
        self.assertEqual((other.vs_ai,other.level),(False,"Hard"))
        other.guard(other.new); other.draw(); self.assertTrue(other.ask); self.assertEqual(len(other.buttons),2)
        self.assertEqual(len(other.game.history),1); other.confirm(); self.assertEqual(len(other.game.history),0); self.assertIsNone(other.saved())

    def test_hint_is_legal(self):
        app=main.App(); app.vs_ai=False; app.new(); app.go("play"); app.draw(); app.ask_hint()
        for _ in range(200):
            if app.hint: break
            time.sleep(.05)
        self.assertIn(app.hint[1],app.game.legal_moves()); app.draw()

class Startup(unittest.TestCase):
    def test_click_before_first_frame(self):
        # in a browser, the click that starts the game can arrive before anything is drawn
        app=main.App(); app.click((500,350)); app.draw()
        self.assertEqual(app.scene,"menu")

    def test_every_piece_style_draws(self):
        app=main.App(); app.draw(); seen=[]
        while app.style not in seen:
            seen.append(app.style); app.variant="chaturanga_forward"; app.draw(); app.restyle(); app.draw()
        self.assertEqual(len(seen),7)

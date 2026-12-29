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

class Extra(unittest.TestCase):
    def test_practice_record_review_and_increment(self):
        app=main.App(); app.auto=main.SAVE.with_name("auto.json")
        for v in main.Game.__init__.__globals__["VARIANTS"]:
            app.variant=v
            for n in range(6):
                app.learn(n); app.draw(); self.assertTrue(app.want)
        app.variant="shatranj"; app.vs_ai=True; app.level="Easy"; app.limit="5 min +3s"; app.new(); app.go("play"); app.draw()
        app.game.make_move("e2e3"); app.draw(); self.assertEqual(app.used[1],-3)
        app.game.load_position("R5k1/1R6/8/8/8/8/p7/6K1 b"); app.game.history.append((app.game.board[:],1,0,"","a1a8","."))
        app.note_result(); app.note_result(); self.assertEqual(app.record()["shatranj/Easy"],[1,0,0])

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

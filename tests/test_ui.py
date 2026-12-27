import os, unittest
os.environ.setdefault("SDL_VIDEODRIVER","dummy"); os.environ.setdefault("SDL_AUDIODRIVER","dummy")
import main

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

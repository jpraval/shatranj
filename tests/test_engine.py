import unittest, time, random
from shatranj.engine import Game, VARIANTS
from shatranj.ai import choose

def G(pos,v="shatranj"): return Game(v,pos)
def targets(g,sq): return {m[2:] for m in g.legal_moves() if m[:2]==sq}

class Rules(unittest.TestCase):
    def test_piece_movement(self):
        for v in VARIANTS:
            for p,n in (("F",4),("B",4),("N",8),("R",14)):
                g=G(f"7k/p7/8/8/3{p}4/8/P7/K7 w",v)
                self.assertEqual(len(targets(g,"d4")),n,p)
            self.assertEqual(len(targets(G("7k/p7/8/8/3K4/8/P7/8 w",v),"d4")),8)
    def test_fil_jumps(self):
        self.assertEqual(targets(Game(),"c1"),{"a3","e3"})
    def test_pawn(self):
        g=G("7k/8/8/8/8/2ppp3/3P4/K7 w")
        self.assertEqual(targets(g,"d2"),{"c3","e3"})
        self.assertNotIn("a2a4",Game().legal_moves())
    def test_promotion(self):
        g=G("7k/P7/8/8/8/8/p7/6K1 w"); g.make_move("a7a8")
        self.assertEqual(g.board[56],"F")
        with self.assertRaises(ValueError): Game().make_move("e2e8q")
    def test_pin_and_invalid(self):
        g=G("4r2k/8/8/8/8/8/4N3/4K2P w")
        self.assertFalse(targets(g,"e2"))
        with self.assertRaises(ValueError): g.make_move("e2c3")
        with self.assertRaises(ValueError): G("8/8/8/8/8/8/8/K7 w")
    def test_checkmate(self):
        self.assertEqual(G("R5k1/1R6/8/8/8/8/p7/6K1 b").status(),(1,"checkmate"))
    def test_stalemate_differs(self):
        pos="7k/8/5N2/8/8/p7/P7/K5R1 b"
        self.assertEqual(G(pos).status(),(1,"stalemate"))
        self.assertEqual(G(pos,"chaturanga").status(),(-1,"stalemate"))
    def test_bare_king(self):
        for v in VARIANTS:
            self.assertEqual(G("7k/8/8/8/8/8/P7/K7 b",v).status(),(1,"bare king"))
            g=G("7k/8/8/8/8/8/1r6/K2R4 w",v)  # white may still bare black
            self.assertEqual(g.status(),None); g.make_move("a1b2")
            self.assertEqual(g.status(),(1,"bare king"))
            g=G("8/8/8/8/8/6k1/1r6/K6R w",v); g.make_move("a1b2")
            self.assertEqual(g.status()[0],1)
    def test_counter_bare_draw(self):
        g=G("7k/7R/8/8/8/8/8/K7 b")
        self.assertIsNone(g.status()); g.make_move("h8h7")
        self.assertEqual(g.status(),(0,"both kings bare"))
        for v in ("chaturanga","chaturanga_forward","chaturanga_straight"):
            self.assertEqual(G("7k/7R/8/8/8/8/8/K7 b",v).status(),(1,"bare king"))
    def test_state(self):
        g=Game(); start=g.position()
        g.make_move("e2e3"); self.assertEqual(g.turn,-1)
        after=g.position(); g.undo(); self.assertEqual(g.position(),start)
        g.redo(); self.assertEqual(g.position(),after)
        self.assertEqual(Game.from_json(g.to_json()).position(),after)
        self.assertEqual(G(after).position(),after)
    def test_repetition_safeguard(self):
        g=Game(modern_draws=True)
        for m in ["b1c3","b8c6","c3b1","c6b8"]*2: g.make_move(m)
        self.assertEqual(g.status()[0],0)

class Spec(unittest.TestCase):
    def test_elephant_options(self):
        forward=G("7k/p7/8/8/3E4/8/P7/K7 w","chaturanga_forward")
        self.assertEqual(targets(forward,"d4"),{"c3","e3","c5","e5","d5"})
        straight=G("7k/p7/8/8/3H4/8/P7/K7 w","chaturanga_straight")
        self.assertEqual(targets(straight,"d4"),{"d2","d6","b4","f4"})
        with self.assertRaises(ValueError): G("8/p7/8/4k3/4E3/8/P7/K7 w","chaturanga_forward")  # forward step gives check
        check=G("8/p7/8/4k3/4E3/8/P7/K7 b","chaturanga_forward")
        self.assertNotIn("e5d5",check.legal_moves())
        g=Game("chaturanga_straight")
        self.assertEqual((g.board[0],g.board[2]),("H","R")); self.assertEqual(targets(g,"a1"),{"a3"})
    def test_opening_moves(self):
        for v in ("shatranj","chaturanga"):
            g=Game(v); self.assertEqual(len(g.legal_moves()),16)
            self.assertEqual(targets(g,"c1"),{"a3","e3"})
            self.assertFalse(targets(g,"d1")|targets(g,"e1"))
    def test_kings_face(self):
        for v in ("shatranj","chaturanga"):
            b=Game(v).board; self.assertEqual((b[3],b[4],b[59],b[60]),("F","K","f","k"))
    def test_stalemate_inversion(self):
        pos="7k/8/5N2/8/8/p7/P7/K5R1 b"
        self.assertEqual([G(pos,v).status()[0] for v in ("shatranj","chaturanga")],[1,-1])
    def test_bare_king_reply(self):
        self.assertIsNone(G("7k/7R/8/8/8/8/8/K7 b").status())
        for v in VARIANTS:
            self.assertEqual(G("7k/8/8/8/8/8/7R/K7 b",v).status(),(1,"bare king"))
    def test_safeguards_off(self):
        for v in VARIANTS:
            g=Game(v)
            for m in ["b1c3","b8c6","c3b1","c6b8"]*3: g.make_move(m)
            self.assertIsNone(g.status())
    def test_fifty_moves(self):
        g=Game(modern_draws=True); g.quiet=99; self.assertIsNone(g.status())
        g.quiet=100; self.assertEqual(g.status()[0],0)

class Puzzles(unittest.TestCase):
    def test_solutions_end_in_mate(self):
        from shatranj import puzzles as pz
        for p in pz.PUZZLES:
            g=G(p["position"])
            self.assertIsNone(pz.solve(g,p["moves"]-1))
            for n in range(p["moves"],0,-1):
                m=pz.solve(g,n); self.assertIsNotNone(m); g.make_move(m)
                if g.status(): break
                g.make_move(pz.defend(g,n-1))
            self.assertEqual(g.status(),(1,"checkmate"))

class Shuffled(unittest.TestCase):
    def test_setups(self):
        from shatranj import shuffle
        counts={"shatranj":4320,"chaturanga":4320,"chaturanga_straight":2880,"chaturanga_forward":5040}
        for v,total in counts.items():
            rows=shuffle.arrangements(v); self.assertEqual(len(set(rows)),total)
            for n in (1,total//2,total):
                start=shuffle.position(v,n); g=Game(v,start)
                self.assertEqual(shuffle.number(v,start) or n,n)
                self.assertEqual([p.upper() for p in g.board[:8]],[p.upper() for p in g.board[56:]])
                self.assertEqual(Game.from_json(g.to_json()).position(),start)
                g.make_move(choose(g,"Beginner"))
        for row in shuffle.arrangements("shatranj"):
            a,b=row.index("B"),row.rindex("B"); self.assertNotEqual(a%4,b%4)

class Explanations(unittest.TestCase):
    def test_stalemate_and_bare_king_explained_per_variant(self):
        from shatranj.explain import explain
        for v,word in (("shatranj","causes"),("chaturanga","stalemated player wins")):
            g=Game(v); self.assertIn(word,explain(g,1,"stalemate")[1])
        self.assertIn("first",explain(Game("chaturanga"),1,"bare king")[1])
        self.assertIn("reply",explain(Game(),1,"bare king")[1])

class AI(unittest.TestCase):
    def test_mate_in_one(self):
        for v in VARIANTS:
            g=G("6k1/1R6/8/8/8/8/p7/R5K1 w",v); g.make_move(choose(g,"Easy"))
            self.assertEqual(g.status()[0],1)
    def test_bare_king_taken(self):
        g=G("7k/8/8/8/8/8/P2r4/K2R4 w"); g.make_move(choose(g,"Easy"))
        self.assertEqual(g.status(),(1,"bare king"))
    def test_full_games_legal(self):
        random.seed(1)
        for v in VARIANTS:
            g=Game(v,modern_draws=True)
            for n in range(60):
                if g.status(): break
                g.make_move(choose(g,"Easy") if n%2 else random.choice(g.legal_moves()))
    def test_analysis_line_is_legal(self):
        for v in VARIANTS:
            g=Game(v); seen=[]; choose(g,"Normal",seen.append)
            self.assertEqual([d["depth"] for d in seen],[1,2,3])
            for m in seen[-1]["pv"]: g.make_move(m)
    def test_avoids_repetition_when_ahead(self):
        g=Game("shatranj","1n1nk3/8/8/8/8/8/8/R1N1K1NR w",True)
        first=choose(g,"Easy"); g.make_move(first); after=g.board[:]; g.undo()
        g.history.append((after,-1,0,"",first,"."))  # pretend we have been there
        self.assertNotEqual(choose(g,"Easy"),first)
    def test_makes_progress_before_fifty_move_draw(self):
        for level in ("Easy","Normal"):
            g=Game("shatranj","1n1nk3/8/8/8/8/8/P7/R1N1K1NR w",True); g.quiet=98
            self.assertEqual(choose(g,level),"a2a3")     # the only move that resets the count
    def test_time_limit(self):
        t=time.monotonic(); self.assertIn(choose(Game(),"Expert"),Game().legal_moves())
        self.assertLess(time.monotonic()-t,7)

if __name__=="__main__": unittest.main()

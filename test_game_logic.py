import unittest
from game_logic import Game, GameError, BOARD
class TestGame(unittest.TestCase):
 def setUp(self): self.g=Game(["A","B"])
 def test_setup(self):
  self.assertEqual(len(BOARD),16); self.assertEqual(self.g.players[0]["money"],500)
 def test_players(self):
  with self.assertRaises(GameError): Game(["A"])
 def test_wrong_player(self):
  with self.assertRaises(GameError): self.g.roll(1,"x")
 def test_eight_rounds(self):
  for r in range(8):
   for p in range(2):
    self.g.phase="end"; self.g.end(p,f"{r}-{p}")
  self.assertEqual(self.g.phase,"finished")
if __name__=="__main__": unittest.main()

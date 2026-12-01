import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.model import Problem
class ModelTests(unittest.TestCase):
 def setUp(self):
  from src.model import Item
  self.p=Problem([Item(1,'A','x',100,100,10),Item(2,'B','x',200,200,20),Item(3,'C','x',300,300,30)],[(1,2)],400,400)
 def test_feasible(self): self.assertTrue(self.p.evaluate([1,0,1])['feasible'])
 def test_conflict(self): self.assertFalse(self.p.evaluate([1,1,0])['feasible'])
 def test_repair(self): self.assertTrue(self.p.evaluate(self.p.repair([1,1,1]))['feasible'])
if __name__=='__main__': unittest.main()

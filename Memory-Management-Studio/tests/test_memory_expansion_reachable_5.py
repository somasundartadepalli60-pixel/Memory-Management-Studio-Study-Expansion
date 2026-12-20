import unittest
from engine import simulate, compare, config, holes, pack, memory_stats, reachable


class MemoryRegression(unittest.TestCase):
    def test_reachable_5(self):
        objects = {1: {'refs': [2]}, 2: {'refs': [3]}, 3: {'refs': [4]}, 4: {'refs': [5]}, 5: {'refs': []}, 6: {'refs': []}}
        self.assertEqual(reachable(objects, [1]), set(range(1, 6)))
        self.assertEqual(reachable(objects, []), set())
        self.assertEqual(reachable(objects, [6]), {6})
        self.assertEqual(reachable(objects, [-1]), set())


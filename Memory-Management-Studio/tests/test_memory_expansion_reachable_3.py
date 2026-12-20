import unittest
from engine import simulate, compare, config, holes, pack, memory_stats, reachable


class MemoryRegression(unittest.TestCase):
    def test_reachable_3(self):
        objects = {1: {'refs': [2]}, 2: {'refs': [3]}, 3: {'refs': []}, 4: {'refs': []}}
        self.assertEqual(reachable(objects, [1]), set(range(1, 4)))
        self.assertEqual(reachable(objects, []), set())
        self.assertEqual(reachable(objects, [4]), {4})
        self.assertEqual(reachable(objects, [-1]), set())


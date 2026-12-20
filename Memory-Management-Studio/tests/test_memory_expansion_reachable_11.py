import unittest
from engine import simulate, compare, config, holes, pack, memory_stats, reachable


class MemoryRegression(unittest.TestCase):
    def test_reachable_11(self):
        objects = {1: {'refs': [2]}, 2: {'refs': [3]}, 3: {'refs': [4]}, 4: {'refs': [5]}, 5: {'refs': [6]}, 6: {'refs': [7]}, 7: {'refs': [8]}, 8: {'refs': [9]}, 9: {'refs': [10]}, 10: {'refs': [11]}, 11: {'refs': []}, 12: {'refs': []}}
        self.assertEqual(reachable(objects, [1]), set(range(1, 12)))
        self.assertEqual(reachable(objects, []), set())
        self.assertEqual(reachable(objects, [12]), {12})
        self.assertEqual(reachable(objects, [-1]), set())


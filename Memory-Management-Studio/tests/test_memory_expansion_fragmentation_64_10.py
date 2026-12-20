import unittest
from engine import simulate, compare, config, holes, pack, memory_stats, reachable


class MemoryRegression(unittest.TestCase):
    def test_fragmentation_64_10(self):
        s = memory_stats([{'id': 1, 'start': 0, 'size': 10}, {'id': 2, 'start': 20, 'size': 10}], 64)
        self.assertEqual(s['used'], 20)
        self.assertEqual(s['free'], 44)
        self.assertEqual(s['largest_hole'], 34)
        self.assertEqual(s['fragmentation'], 22.73)


import unittest
from engine import simulate, compare, config, holes, pack, memory_stats, reachable


class MemoryRegression(unittest.TestCase):
    def test_fragmentation_64_6(self):
        s = memory_stats([{'id': 1, 'start': 0, 'size': 6}, {'id': 2, 'start': 12, 'size': 6}], 64)
        self.assertEqual(s['used'], 12)
        self.assertEqual(s['free'], 52)
        self.assertEqual(s['largest_hole'], 46)
        self.assertEqual(s['fragmentation'], 11.54)


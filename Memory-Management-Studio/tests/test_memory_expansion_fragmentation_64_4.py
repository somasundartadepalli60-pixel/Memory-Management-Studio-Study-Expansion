import unittest
from engine import simulate, compare, config, holes, pack, memory_stats, reachable


class MemoryRegression(unittest.TestCase):
    def test_fragmentation_64_4(self):
        s = memory_stats([{'id': 1, 'start': 0, 'size': 4}, {'id': 2, 'start': 8, 'size': 4}], 64)
        self.assertEqual(s['used'], 8)
        self.assertEqual(s['free'], 56)
        self.assertEqual(s['largest_hole'], 52)
        self.assertEqual(s['fragmentation'], 7.14)


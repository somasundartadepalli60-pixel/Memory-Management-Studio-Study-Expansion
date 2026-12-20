import unittest
from engine import simulate, compare, config, holes, pack, memory_stats, reachable


class MemoryRegression(unittest.TestCase):
    def test_fragmentation_32_6(self):
        s = memory_stats([{'id': 1, 'start': 0, 'size': 6}, {'id': 2, 'start': 12, 'size': 6}], 32)
        self.assertEqual(s['used'], 12)
        self.assertEqual(s['free'], 20)
        self.assertEqual(s['largest_hole'], 14)
        self.assertEqual(s['fragmentation'], 30.0)


import unittest
from engine import simulate, compare, config, holes, pack, memory_stats, reachable


class MemoryRegression(unittest.TestCase):
    def test_fragmentation_32_4(self):
        s = memory_stats([{'id': 1, 'start': 0, 'size': 4}, {'id': 2, 'start': 8, 'size': 4}], 32)
        self.assertEqual(s['used'], 8)
        self.assertEqual(s['free'], 24)
        self.assertEqual(s['largest_hole'], 20)
        self.assertEqual(s['fragmentation'], 16.67)


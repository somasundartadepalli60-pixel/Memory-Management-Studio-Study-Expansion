import unittest
from engine import simulate, compare, config, holes, pack, memory_stats, reachable


class MemoryRegression(unittest.TestCase):
    def test_fragmentation_32_10(self):
        s = memory_stats([{'id': 1, 'start': 0, 'size': 10}, {'id': 2, 'start': 20, 'size': 10}], 32)
        self.assertEqual(s['used'], 20)
        self.assertEqual(s['free'], 12)
        self.assertEqual(s['largest_hole'], 10)
        self.assertEqual(s['fragmentation'], 16.67)


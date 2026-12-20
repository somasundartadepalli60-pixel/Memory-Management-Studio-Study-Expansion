import unittest
from engine import simulate, compare, config, holes, pack, memory_stats, reachable


class MemoryRegression(unittest.TestCase):
    def test_fragmentation_32_8(self):
        s = memory_stats([{'id': 1, 'start': 0, 'size': 8}, {'id': 2, 'start': 16, 'size': 8}], 32)
        self.assertEqual(s['used'], 16)
        self.assertEqual(s['free'], 16)
        self.assertEqual(s['largest_hole'], 8)
        self.assertEqual(s['fragmentation'], 50.0)


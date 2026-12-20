import unittest
from engine import simulate, compare, config, holes, pack, memory_stats, reachable


class MemoryRegression(unittest.TestCase):
    def test_fragmentation_64_8(self):
        s = memory_stats([{'id': 1, 'start': 0, 'size': 8}, {'id': 2, 'start': 16, 'size': 8}], 64)
        self.assertEqual(s['used'], 16)
        self.assertEqual(s['free'], 48)
        self.assertEqual(s['largest_hole'], 40)
        self.assertEqual(s['fragmentation'], 16.67)


import unittest
from engine import simulate, compare, config, holes, pack, memory_stats, reachable


class MemoryRegression(unittest.TestCase):
    def test_fragmentation_32_2(self):
        s = memory_stats([{'id': 1, 'start': 0, 'size': 2}, {'id': 2, 'start': 4, 'size': 2}], 32)
        self.assertEqual(s['used'], 4)
        self.assertEqual(s['free'], 28)
        self.assertEqual(s['largest_hole'], 26)
        self.assertEqual(s['fragmentation'], 7.14)


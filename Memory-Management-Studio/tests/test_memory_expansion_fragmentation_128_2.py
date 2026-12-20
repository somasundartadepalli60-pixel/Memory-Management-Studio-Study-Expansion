import unittest
from engine import simulate, compare, config, holes, pack, memory_stats, reachable


class MemoryRegression(unittest.TestCase):
    def test_fragmentation_128_2(self):
        s = memory_stats([{'id': 1, 'start': 0, 'size': 2}, {'id': 2, 'start': 4, 'size': 2}], 128)
        self.assertEqual(s['used'], 4)
        self.assertEqual(s['free'], 124)
        self.assertEqual(s['largest_hole'], 122)
        self.assertEqual(s['fragmentation'], 1.61)


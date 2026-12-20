import unittest
from engine import simulate, compare, config, holes, pack, memory_stats, reachable


class MemoryRegression(unittest.TestCase):
    def test_exhaustion_worst_8(self):
        r = simulate({'mode': 'allocation', 'strategy': 'worst', 'capacity': 8, 'max_size': 1, 'release': 0, 'steps': 18})
        self.assertEqual(r['summary']['allocated'], 8)
        self.assertEqual(r['summary']['failed'], 10)
        self.assertEqual(r['summary']['released'], 0)
        self.assertEqual(r['summary']['free'], 0)
        self.assertEqual(r['summary']['used'], 8)
        self.assertEqual(r['summary']['fragmentation'], 0)


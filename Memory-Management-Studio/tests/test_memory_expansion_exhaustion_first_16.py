import unittest
from engine import simulate, compare, config, holes, pack, memory_stats, reachable


class MemoryRegression(unittest.TestCase):
    def test_exhaustion_first_16(self):
        r = simulate({'mode': 'allocation', 'strategy': 'first', 'capacity': 16, 'max_size': 1, 'release': 0, 'steps': 26})
        self.assertEqual(r['summary']['allocated'], 16)
        self.assertEqual(r['summary']['failed'], 10)
        self.assertEqual(r['summary']['released'], 0)
        self.assertEqual(r['summary']['free'], 0)
        self.assertEqual(r['summary']['used'], 16)
        self.assertEqual(r['summary']['fragmentation'], 0)


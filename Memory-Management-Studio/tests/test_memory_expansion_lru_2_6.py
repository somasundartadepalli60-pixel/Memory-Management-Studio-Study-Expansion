import unittest
from engine import simulate, compare, config, holes, pack, memory_stats, reachable


class MemoryRegression(unittest.TestCase):
    def test_lru_2_6(self):
        r = simulate({'mode': 'paging', 'strategy': 'lru', 'frames': 2, 'pages': 2, 'trace': [0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1]})
        self.assertEqual(r['summary']['faults'], 2)
        self.assertEqual(r['summary']['hits'], 10)
        self.assertEqual(r['summary']['evictions'], 0)
        self.assertEqual(r['summary']['writebacks'], 0)


import unittest
from engine import simulate, compare, config, holes, pack, memory_stats, reachable


class MemoryRegression(unittest.TestCase):
    def test_lru_3_2(self):
        r = simulate({'mode': 'paging', 'strategy': 'lru', 'frames': 3, 'pages': 3, 'trace': [0, 1, 2, 0, 1, 2]})
        self.assertEqual(r['summary']['faults'], 3)
        self.assertEqual(r['summary']['hits'], 3)
        self.assertEqual(r['summary']['evictions'], 0)
        self.assertEqual(r['summary']['writebacks'], 0)


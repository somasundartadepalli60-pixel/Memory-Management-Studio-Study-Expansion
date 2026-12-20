import unittest
from engine import simulate, compare, config, holes, pack, memory_stats, reachable


class MemoryRegression(unittest.TestCase):
    def test_lru_1_5(self):
        r = simulate({'mode': 'paging', 'strategy': 'lru', 'frames': 1, 'pages': 1, 'trace': [0, 0, 0, 0, 0]})
        self.assertEqual(r['summary']['faults'], 1)
        self.assertEqual(r['summary']['hits'], 4)
        self.assertEqual(r['summary']['evictions'], 0)
        self.assertEqual(r['summary']['writebacks'], 0)


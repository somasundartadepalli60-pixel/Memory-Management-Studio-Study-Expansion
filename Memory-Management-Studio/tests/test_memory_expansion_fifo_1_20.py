import unittest
from engine import simulate, compare, config, holes, pack, memory_stats, reachable


class MemoryRegression(unittest.TestCase):
    def test_fifo_1_20(self):
        r = simulate({'mode': 'paging', 'strategy': 'fifo', 'frames': 1, 'pages': 20, 'trace': [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19], 'write': 0})
        self.assertEqual(r['summary']['faults'], 40)
        self.assertEqual(r['summary']['hits'], 0)
        self.assertEqual(r['summary']['evictions'], 39)
        self.assertEqual(r['summary']['writebacks'], 0)


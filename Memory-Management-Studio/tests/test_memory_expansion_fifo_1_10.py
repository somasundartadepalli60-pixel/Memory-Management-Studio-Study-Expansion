import unittest
from engine import simulate, compare, config, holes, pack, memory_stats, reachable


class MemoryRegression(unittest.TestCase):
    def test_fifo_1_10(self):
        r = simulate({'mode': 'paging', 'strategy': 'fifo', 'frames': 1, 'pages': 10, 'trace': [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9], 'write': 0})
        self.assertEqual(r['summary']['faults'], 20)
        self.assertEqual(r['summary']['hits'], 0)
        self.assertEqual(r['summary']['evictions'], 19)
        self.assertEqual(r['summary']['writebacks'], 0)


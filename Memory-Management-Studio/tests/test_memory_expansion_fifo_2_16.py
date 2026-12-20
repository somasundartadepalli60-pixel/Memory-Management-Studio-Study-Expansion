import unittest
from engine import simulate, compare, config, holes, pack, memory_stats, reachable


class MemoryRegression(unittest.TestCase):
    def test_fifo_2_16(self):
        r = simulate({'mode': 'paging', 'strategy': 'fifo', 'frames': 2, 'pages': 16, 'trace': [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15], 'write': 0})
        self.assertEqual(r['summary']['faults'], 32)
        self.assertEqual(r['summary']['hits'], 0)
        self.assertEqual(r['summary']['evictions'], 30)
        self.assertEqual(r['summary']['writebacks'], 0)


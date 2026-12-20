import unittest
from engine import simulate, compare, config, holes, pack, memory_stats, reachable


class MemoryRegression(unittest.TestCase):
    def test_fifo_3_8(self):
        r = simulate({'mode': 'paging', 'strategy': 'fifo', 'frames': 3, 'pages': 8, 'trace': [0, 1, 2, 3, 4, 5, 6, 7, 0, 1, 2, 3, 4, 5, 6, 7], 'write': 0})
        self.assertEqual(r['summary']['faults'], 16)
        self.assertEqual(r['summary']['hits'], 0)
        self.assertEqual(r['summary']['evictions'], 13)
        self.assertEqual(r['summary']['writebacks'], 0)


import unittest
from engine import simulate, compare, config, holes, pack, memory_stats, reachable


class MemoryRegression(unittest.TestCase):
    def test_writeback_fifo_8(self):
        r = simulate({'mode': 'paging', 'strategy': 'fifo', 'frames': 8, 'pages': 9, 'trace': [0, 1, 2, 3, 4, 5, 6, 7, 8], 'write': 100})
        self.assertEqual(r['summary']['faults'], 9)
        self.assertEqual(r['summary']['evictions'], 1)
        self.assertEqual(r['summary']['writebacks'], 1)
        self.assertTrue(r['events'][-1]['dirty_victim'])


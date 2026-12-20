import unittest
from engine import simulate, compare, config, holes, pack, memory_stats, reachable


class MemoryRegression(unittest.TestCase):
    def test_writeback_fifo_2(self):
        r = simulate({'mode': 'paging', 'strategy': 'fifo', 'frames': 2, 'pages': 3, 'trace': [0, 1, 2], 'write': 100})
        self.assertEqual(r['summary']['faults'], 3)
        self.assertEqual(r['summary']['evictions'], 1)
        self.assertEqual(r['summary']['writebacks'], 1)
        self.assertTrue(r['events'][-1]['dirty_victim'])


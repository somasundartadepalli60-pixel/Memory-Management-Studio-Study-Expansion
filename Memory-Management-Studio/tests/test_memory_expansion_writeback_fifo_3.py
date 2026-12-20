import unittest
from engine import simulate, compare, config, holes, pack, memory_stats, reachable


class MemoryRegression(unittest.TestCase):
    def test_writeback_fifo_3(self):
        r = simulate({'mode': 'paging', 'strategy': 'fifo', 'frames': 3, 'pages': 4, 'trace': [0, 1, 2, 3], 'write': 100})
        self.assertEqual(r['summary']['faults'], 4)
        self.assertEqual(r['summary']['evictions'], 1)
        self.assertEqual(r['summary']['writebacks'], 1)
        self.assertTrue(r['events'][-1]['dirty_victim'])


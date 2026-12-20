import unittest
from engine import simulate, compare, config, holes, pack, memory_stats, reachable


class MemoryRegression(unittest.TestCase):
    def test_optimal_2_3(self):
        cfg = {'mode': 'paging', 'frames': 2, 'pages': 12, 'steps': 80, 'seed': 3, 'pattern': 'random'}
        optimal = simulate(dict(cfg, strategy='optimal'))
        for strategy in ('fifo', 'lru', 'clock'):
            other = simulate(dict(cfg, strategy=strategy))
            self.assertLessEqual(optimal['summary']['faults'], other['summary']['faults'])
        self.assertEqual(optimal['summary']['hits'] + optimal['summary']['faults'], 80)


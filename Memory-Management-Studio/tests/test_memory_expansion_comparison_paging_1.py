import unittest
from engine import simulate, compare, config, holes, pack, memory_stats, reachable


class MemoryRegression(unittest.TestCase):
    def test_comparison_paging_1(self):
        cfg = {'mode': 'paging', 'seed': 1, 'steps': 40}
        results = compare(cfg)
        self.assertEqual([x['strategy'] for x in results], ['fifo', 'lru', 'optimal', 'clock'])
        for item in results:
            expected = simulate(dict(cfg, strategy=item['strategy']))
            self.assertEqual(item['summary'], expected['summary'])


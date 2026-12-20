import unittest
from engine import simulate, compare, config, holes, pack, memory_stats, reachable


class MemoryRegression(unittest.TestCase):
    def test_comparison_allocation_10(self):
        cfg = {'mode': 'allocation', 'seed': 10, 'steps': 40}
        results = compare(cfg)
        self.assertEqual([x['strategy'] for x in results], ['first', 'best', 'worst', 'next'])
        for item in results:
            expected = simulate(dict(cfg, strategy=item['strategy']))
            self.assertEqual(item['summary'], expected['summary'])


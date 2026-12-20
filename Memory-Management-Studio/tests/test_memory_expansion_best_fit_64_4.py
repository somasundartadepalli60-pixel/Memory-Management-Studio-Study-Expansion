import unittest
from engine import simulate, compare, config, holes, pack, memory_stats, reachable


class MemoryRegression(unittest.TestCase):
    def test_best_fit_64_4(self):
        r = simulate({'mode': 'allocation', 'strategy': 'best', 'capacity': 64, 'max_size': 16, 'steps': 50, 'seed': 4})
        for event in r['events']:
            self.assertEqual(event['used'] + event['free'], 64)
            blocks = event['blocks']
            for left, right in zip(blocks, blocks[1:]):
                self.assertLessEqual(left['start'] + left['size'], right['start'])
            for b in blocks:
                self.assertGreaterEqual(b['start'], 0)
                self.assertLessEqual(b['start'] + b['size'], 64)


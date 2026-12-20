import unittest
from engine import simulate, compare, config, holes, pack, memory_stats, reachable


class MemoryRegression(unittest.TestCase):
    def test_next_fit_10(self):
        r = simulate({'mode': 'allocation', 'strategy': 'next', 'capacity': 64, 'max_size': 12, 'release': 30, 'steps': 100, 'seed': 10})
        for event in r['events']:
            blocks = event['blocks']
            self.assertEqual(event['used'] + event['free'], 64)
            for b in blocks:
                self.assertTrue(0 <= b['start'] < 64)
                self.assertLessEqual(b['start'] + b['size'], 64)
            for a, b in zip(blocks, blocks[1:]):
                self.assertLessEqual(a['start'] + a['size'], b['start'])


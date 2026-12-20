import unittest
from engine import simulate, compare, config, holes, pack, memory_stats, reachable


class MemoryRegression(unittest.TestCase):
    def test_worst_fit_10(self):
        r = simulate({'mode': 'allocation', 'strategy': 'worst', 'capacity': 96, 'max_size': 20, 'release': 40, 'steps': 80, 'seed': 10})
        self.assertEqual(len(r['events']), 80)
        for event in r['events']:
            self.assertEqual(event['used'] + event['free'], 96)
            self.assertEqual(event['used'], sum(b['size'] for b in event['blocks']))
            self.assertLessEqual(event['largest_hole'], event['free'])
            self.assertEqual(len({b['id'] for b in event['blocks']}), len(event['blocks']))


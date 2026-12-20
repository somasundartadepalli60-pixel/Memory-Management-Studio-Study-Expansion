import unittest
from engine import simulate, compare, config, holes, pack, memory_stats, reachable


class MemoryRegression(unittest.TestCase):
    def test_first_fit_10(self):
        r = simulate({'mode': 'allocation', 'strategy': 'first', 'capacity': 128, 'max_size': 24, 'release': 35, 'steps': 60, 'seed': 10})
        s = r['summary']
        self.assertEqual(s['allocated'] + s['released'] + s['failed'], 60)
        self.assertEqual(s['used'] + s['free'], 128)
        self.assertEqual(s['allocated'] - s['released'], len(r['events'][-1]['blocks']))
        for event in r['events']:
            self.assertEqual(event['used'] + event['free'], 128)
            self.assertEqual(event['used'], sum(b['size'] for b in event['blocks']))
            self.assertTrue(0 <= event['fragmentation'] <= 100)


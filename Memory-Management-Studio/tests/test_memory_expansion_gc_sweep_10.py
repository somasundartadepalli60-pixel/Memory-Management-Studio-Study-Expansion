import unittest
from engine import simulate, compare, config, holes, pack, memory_stats, reachable


class MemoryRegression(unittest.TestCase):
    def test_gc_sweep_10(self):
        r = simulate({'mode': 'gc', 'strategy': 'sweep', 'capacity': 128, 'max_size': 12, 'interval': 8, 'release': 40, 'steps': 80, 'seed': 10})
        s = r['summary']
        self.assertEqual(s['allocated'] + s['failed'], 80)
        self.assertEqual(s['used'] + s['free'], 128)
        self.assertGreaterEqual(s['collections'], 10)
        self.assertEqual(s['live_objects'], len(r['events'][-1]['blocks']))
        for event in r['events']:
            self.assertEqual(event['used'] + event['free'], 128)
            self.assertEqual(event['garbage'], sum(b['size'] for b in event['blocks'] if not b['reachable']))
            self.assertTrue(set(event['roots']).issubset({b['id'] for b in event['blocks']}))


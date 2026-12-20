import unittest
from engine import simulate, compare, config, holes, pack, memory_stats, reachable


class MemoryRegression(unittest.TestCase):
    def test_clock_1_4(self):
        r = simulate({'mode': 'paging', 'strategy': 'clock', 'frames': 1, 'pages': 16, 'steps': 100, 'seed': 4})
        self.assertEqual(r['summary']['hits'] + r['summary']['faults'], 100)
        for event in r['events']:
            self.assertEqual(len(event['frames']), 1)
            resident = [b['page'] for b in event['frames'] if b is not None]
            self.assertEqual(len(resident), len(set(resident)))
            self.assertIn(event['page'], resident)


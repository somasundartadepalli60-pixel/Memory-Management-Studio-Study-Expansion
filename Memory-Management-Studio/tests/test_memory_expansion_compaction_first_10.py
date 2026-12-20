import unittest
from engine import simulate, compare, config, holes, pack, memory_stats, reachable


class MemoryRegression(unittest.TestCase):
    def test_compaction_first_10(self):
        r = simulate({'mode': 'allocation', 'strategy': 'first', 'capacity': 64, 'max_size': 24, 'release': 40, 'compact': True, 'steps': 100, 'seed': 10})
        self.assertGreaterEqual(r['summary']['compactions'], 0)
        self.assertGreaterEqual(r['summary']['moved'], 0)
        for event in r['events']:
            self.assertEqual(event['used'] + event['free'], 64)
            blocks = event['blocks']
            for a, b in zip(blocks, blocks[1:]):
                self.assertLessEqual(a['start'] + a['size'], b['start'])


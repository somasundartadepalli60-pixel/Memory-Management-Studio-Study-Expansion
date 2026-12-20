import unittest
from engine import simulate, compare, config, holes, pack, memory_stats, reachable


class MemoryRegression(unittest.TestCase):
    def test_deterministic_allocation_2(self):
        cfg = {'mode': 'allocation', 'seed': 2, 'steps': 60}
        original = dict(cfg)
        self.assertEqual(simulate(cfg), simulate(dict(cfg)))
        self.assertEqual(cfg, original)


import unittest
from engine import simulate, compare, config, holes, pack, memory_stats, reachable


class MemoryRegression(unittest.TestCase):
    def test_validation_seed_negative(self):
        with self.assertRaises(ValueError):
            config({'seed': -1})


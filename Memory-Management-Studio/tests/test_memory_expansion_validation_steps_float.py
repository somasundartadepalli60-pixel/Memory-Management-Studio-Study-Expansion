import unittest
from engine import simulate, compare, config, holes, pack, memory_stats, reachable


class MemoryRegression(unittest.TestCase):
    def test_validation_steps_float(self):
        with self.assertRaises(ValueError):
            config({'steps': 2.5})


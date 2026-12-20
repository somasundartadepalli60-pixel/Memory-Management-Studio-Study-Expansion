import unittest
from engine import simulate, compare, config, holes, pack, memory_stats, reachable


class MemoryRegression(unittest.TestCase):
    def test_validation_steps_boolean(self):
        with self.assertRaises(ValueError):
            config({'steps': True})


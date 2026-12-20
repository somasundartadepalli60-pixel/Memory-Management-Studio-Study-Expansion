import unittest
from engine import simulate, compare, config, holes, pack, memory_stats, reachable


class MemoryRegression(unittest.TestCase):
    def test_pack_11(self):
        blocks = [{'id': 1, 'start': 11, 'size': 11}, {'id': 2, 'start': 33, 'size': 11}, {'id': 3, 'start': 55, 'size': 11}]
        moved = pack(blocks)
        self.assertEqual(moved, 33)
        self.assertEqual([b['start'] for b in blocks], [0, 11, 22])
        self.assertEqual(sum(b['size'] for b in blocks), 33)
        self.assertEqual(pack(blocks), 0)


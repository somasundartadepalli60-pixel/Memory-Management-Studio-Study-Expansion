import unittest
from engine import simulate, compare, config, holes, pack, memory_stats, reachable


class MemoryRegression(unittest.TestCase):
    def test_pack_1(self):
        blocks = [{'id': 1, 'start': 1, 'size': 1}, {'id': 2, 'start': 3, 'size': 1}, {'id': 3, 'start': 5, 'size': 1}]
        moved = pack(blocks)
        self.assertEqual(moved, 3)
        self.assertEqual([b['start'] for b in blocks], [0, 1, 2])
        self.assertEqual(sum(b['size'] for b in blocks), 3)
        self.assertEqual(pack(blocks), 0)


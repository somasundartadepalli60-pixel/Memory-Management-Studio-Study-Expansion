import unittest
from engine import simulate, compare, config, holes, pack, memory_stats, reachable


class MemoryRegression(unittest.TestCase):
    def test_pack_3(self):
        blocks = [{'id': 1, 'start': 3, 'size': 3}, {'id': 2, 'start': 9, 'size': 3}, {'id': 3, 'start': 15, 'size': 3}]
        moved = pack(blocks)
        self.assertEqual(moved, 9)
        self.assertEqual([b['start'] for b in blocks], [0, 3, 6])
        self.assertEqual(sum(b['size'] for b in blocks), 9)
        self.assertEqual(pack(blocks), 0)


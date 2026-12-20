import unittest
from engine import simulate, compare, config, holes, pack, memory_stats, reachable


class MemoryRegression(unittest.TestCase):
    def test_pack_8(self):
        blocks = [{'id': 1, 'start': 8, 'size': 8}, {'id': 2, 'start': 24, 'size': 8}, {'id': 3, 'start': 40, 'size': 8}]
        moved = pack(blocks)
        self.assertEqual(moved, 24)
        self.assertEqual([b['start'] for b in blocks], [0, 8, 16])
        self.assertEqual(sum(b['size'] for b in blocks), 24)
        self.assertEqual(pack(blocks), 0)


import unittest
from engine import simulate, compare, config, holes, pack, memory_stats, reachable


class MemoryRegression(unittest.TestCase):
    def test_pack_7(self):
        blocks = [{'id': 1, 'start': 7, 'size': 7}, {'id': 2, 'start': 21, 'size': 7}, {'id': 3, 'start': 35, 'size': 7}]
        moved = pack(blocks)
        self.assertEqual(moved, 21)
        self.assertEqual([b['start'] for b in blocks], [0, 7, 14])
        self.assertEqual(sum(b['size'] for b in blocks), 21)
        self.assertEqual(pack(blocks), 0)


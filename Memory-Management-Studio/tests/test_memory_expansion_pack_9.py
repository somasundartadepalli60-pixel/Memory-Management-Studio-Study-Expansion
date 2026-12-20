import unittest
from engine import simulate, compare, config, holes, pack, memory_stats, reachable


class MemoryRegression(unittest.TestCase):
    def test_pack_9(self):
        blocks = [{'id': 1, 'start': 9, 'size': 9}, {'id': 2, 'start': 27, 'size': 9}, {'id': 3, 'start': 45, 'size': 9}]
        moved = pack(blocks)
        self.assertEqual(moved, 27)
        self.assertEqual([b['start'] for b in blocks], [0, 9, 18])
        self.assertEqual(sum(b['size'] for b in blocks), 27)
        self.assertEqual(pack(blocks), 0)


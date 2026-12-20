import unittest
from engine import simulate, compare, config, holes, pack, memory_stats, reachable


class MemoryRegression(unittest.TestCase):
    def test_pack_2(self):
        blocks = [{'id': 1, 'start': 2, 'size': 2}, {'id': 2, 'start': 6, 'size': 2}, {'id': 3, 'start': 10, 'size': 2}]
        moved = pack(blocks)
        self.assertEqual(moved, 6)
        self.assertEqual([b['start'] for b in blocks], [0, 2, 4])
        self.assertEqual(sum(b['size'] for b in blocks), 6)
        self.assertEqual(pack(blocks), 0)


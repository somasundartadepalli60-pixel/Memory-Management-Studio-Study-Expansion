import unittest
from engine import simulate, compare, config, holes, pack, memory_stats, reachable


class MemoryRegression(unittest.TestCase):
    def test_pack_6(self):
        blocks = [{'id': 1, 'start': 6, 'size': 6}, {'id': 2, 'start': 18, 'size': 6}, {'id': 3, 'start': 30, 'size': 6}]
        moved = pack(blocks)
        self.assertEqual(moved, 18)
        self.assertEqual([b['start'] for b in blocks], [0, 6, 12])
        self.assertEqual(sum(b['size'] for b in blocks), 18)
        self.assertEqual(pack(blocks), 0)


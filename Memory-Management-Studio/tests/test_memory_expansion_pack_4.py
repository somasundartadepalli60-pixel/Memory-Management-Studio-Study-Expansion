import unittest
from engine import simulate, compare, config, holes, pack, memory_stats, reachable


class MemoryRegression(unittest.TestCase):
    def test_pack_4(self):
        blocks = [{'id': 1, 'start': 4, 'size': 4}, {'id': 2, 'start': 12, 'size': 4}, {'id': 3, 'start': 20, 'size': 4}]
        moved = pack(blocks)
        self.assertEqual(moved, 12)
        self.assertEqual([b['start'] for b in blocks], [0, 4, 8])
        self.assertEqual(sum(b['size'] for b in blocks), 12)
        self.assertEqual(pack(blocks), 0)


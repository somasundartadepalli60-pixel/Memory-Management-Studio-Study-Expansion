import unittest
from engine import simulate, compare, config, holes, pack, memory_stats, reachable


class MemoryRegression(unittest.TestCase):
    def test_pack_5(self):
        blocks = [{'id': 1, 'start': 5, 'size': 5}, {'id': 2, 'start': 15, 'size': 5}, {'id': 3, 'start': 25, 'size': 5}]
        moved = pack(blocks)
        self.assertEqual(moved, 15)
        self.assertEqual([b['start'] for b in blocks], [0, 5, 10])
        self.assertEqual(sum(b['size'] for b in blocks), 15)
        self.assertEqual(pack(blocks), 0)


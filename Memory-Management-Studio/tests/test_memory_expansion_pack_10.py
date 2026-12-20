import unittest
from engine import simulate, compare, config, holes, pack, memory_stats, reachable


class MemoryRegression(unittest.TestCase):
    def test_pack_10(self):
        blocks = [{'id': 1, 'start': 10, 'size': 10}, {'id': 2, 'start': 30, 'size': 10}, {'id': 3, 'start': 50, 'size': 10}]
        moved = pack(blocks)
        self.assertEqual(moved, 30)
        self.assertEqual([b['start'] for b in blocks], [0, 10, 20])
        self.assertEqual(sum(b['size'] for b in blocks), 30)
        self.assertEqual(pack(blocks), 0)


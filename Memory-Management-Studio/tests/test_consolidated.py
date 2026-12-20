"""Data-driven regression suite; original source identifiers are stored in the manifest."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from studio_shared.test_loader import register_cases
from engine import simulate
from engine import simulate, compare, holes, pack, reachable
from engine import simulate, config, compare, holes, pack, reachable, memory_stats
import unittest


def case_0000(self, _case_values):
    c = _case_values[0]
    r = simulate(c)
    events = r['events']
    s = r['summary']
    self.assertEqual(len(events), c['steps'])
    self.assertEqual(s['allocated'] + s['failed'] + s['released'], c['steps'])
    self.assertEqual(len(events[-1]['blocks']), s['allocated'] - s['released'])
    self.assertEqual(s['used'], events[-1]['used'])
    self.assertGreaterEqual(s['moved'], 0)
    if not c['compact']:
        self.assertEqual(s['compactions'], 0)
    for i, e in enumerate(events, 1):
        self.assertEqual(e['step'], i)
        self.assertEqual(e['used'] + e['free'], c['capacity'])
        self.assertEqual(e['used'], sum((b['size'] for b in e['blocks'])))
        self.assertGreaterEqual(e['fragmentation'], 0)
        self.assertLessEqual(e['fragmentation'], 100)
        end = 0
        for b in e['blocks']:
            self.assertGreaterEqual(b['start'], end)
            self.assertGreater(b['size'], 0)
            end = b['start'] + b['size']
            self.assertLessEqual(end, c['capacity'])
        self.assertLessEqual(e['largest_hole'], e['free'])


def case_0001(self, _case_values):
    c = _case_values[0]
    r = simulate(c)
    events = r['events']
    s = r['summary']
    self.assertEqual(len(events), c['steps'])
    self.assertEqual(s['allocated'] + s['failed'], c['steps'])
    self.assertGreaterEqual(s['collections'], c['steps'] // c['interval'])
    self.assertEqual(s['reclaimed'], events[-1]['reclaimed'])
    self.assertEqual(s['live_objects'], len(events[-1]['blocks']))
    self.assertEqual(s['roots'], len(events[-1]['roots']))
    previous = 0
    for i, e in enumerate(events, 1):
        ids = {b['id'] for b in e['blocks']}
        self.assertEqual(e['step'], i)
        self.assertEqual(e['used'] + e['free'], c['capacity'])
        self.assertEqual(e['used'], sum((b['size'] for b in e['blocks'])))
        self.assertEqual(e['garbage'], sum((b['size'] for b in e['blocks'] if not b['reachable'])))
        self.assertTrue(set(e['roots']) <= ids)
        self.assertGreaterEqual(e['reclaimed'], previous)
        previous = e['reclaimed']
        end = 0
        for b in e['blocks']:
            self.assertGreaterEqual(b['start'], end)
            self.assertTrue(set(b['refs']) <= ids)
            self.assertEqual(b['root'], b['id'] in e['roots'])
            if b['root']:
                self.assertTrue(b['reachable'])
            end = b['start'] + b['size']
            self.assertLessEqual(end, c['capacity'])


def case_0002(self, _case_values):
    c = _case_values[0]
    r = simulate(c)
    events = r['events']
    s = r['summary']
    self.assertEqual(len(events), c['steps'])
    self.assertEqual(s['hits'] + s['faults'], c['steps'])
    self.assertEqual(s['evictions'], sum((e['victim'] is not None for e in events)))
    self.assertEqual(s['writebacks'], sum((e['dirty_victim'] for e in events)))
    self.assertEqual(s['hits'], sum((e['hit'] for e in events)))
    self.assertEqual(s['hit_rate'], round(100 * s['hits'] / c['steps'], 2))
    previous = set()
    for i, e in enumerate(events, 1):
        pages = [b['page'] for b in e['frames'] if b is not None]
        self.assertEqual(e['step'], i)
        self.assertEqual(len(e['frames']), c['frames'])
        self.assertEqual(len(pages), len(set(pages)))
        self.assertIn(e['page'], pages)
        self.assertEqual(e['hit'], e['page'] in previous)
        self.assertEqual(e['hits'] + e['faults'], i)
        self.assertTrue(all((0 <= p < c['pages'] for p in pages)))
        if e['victim'] is not None:
            self.assertIn(e['victim'], previous)
            self.assertNotIn(e['victim'], pages)
        previous = set(pages)


def case_0003(self, _case_values):
    trace = [7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2]
    base = dict(mode='paging', frames=3, pages=8, trace=trace)
    for policy, expected in [('fifo', 10), ('lru', 9), ('optimal', 7)]:
        self.assertEqual(simulate(dict(base, strategy=policy))['summary']['faults'], expected)


def case_0004(self, _case_values):
    r = simulate(dict(mode='paging', frames=1, pages=2, trace=[0, 0, 1, 1, 0], write=100))
    self.assertEqual(r['summary']['hits'], 2)
    self.assertEqual(r['summary']['writebacks'], 2)


def case_0005(self, _case_values):
    b = [dict(start=2, size=3), dict(start=8, size=2)]
    self.assertEqual(holes(b, 12), [(0, 2), (5, 3), (10, 2)])
    self.assertEqual(pack(b), 5)
    self.assertEqual(holes(b, 12), [(5, 7)])


def case_0006(self, _case_values):
    graph = {1: {'refs': [2]}, 2: {'refs': [1]}, 3: {'refs': [3]}}
    self.assertEqual(reachable(graph, {1}), {1, 2})
    self.assertEqual(reachable(graph, set()), set())


def case_0007(self, _case_values):
    for c in [None, {'mode': 'paging', 'trace': [999]}, {'mode': 'gc', 'capacity': 0}, {'mode': 'allocation', 'compact': 1}, {'mode': 'paging', 'frames': True}, {'mode': 'paging', 'steps': 201}, {'mode': 'gc', 'strategy': 'fifo'}]:
        with self.subTest(c=c), self.assertRaises(ValueError):
            simulate(c)


def case_0008(self, _case_values):
    c = dict(mode='paging', frames=3, pages=8, seed=42)
    r = compare(c)
    self.assertEqual(len(r), 4)
    self.assertEqual(len({a['summary']['hits'] + a['summary']['faults'] for a in r}), 1)
    self.assertLessEqual(r[2]['summary']['faults'], min((x['summary']['faults'] for x in r)))


def case_0009(self, _case_values):
    for mode in ['allocation', 'paging', 'gc']:
        c = dict(mode=mode, seed=91)
        self.assertEqual(simulate(c), simulate(c))


def case_0010(self, _case_values):
    r = simulate(_case_values[0])
    s = r['summary']
    self.assertEqual(s['allocated'], _case_values[1])
    self.assertEqual(s['failed'], _case_values[2])
    self.assertEqual(s['released'], 0)
    self.assertEqual(s['used'], _case_values[3])
    self.assertEqual(s['free'], _case_values[4])
    self.assertEqual(s['fragmentation'], 0)
    self.assertEqual(len(r['events']), 200)


def case_0011(self, _case_values):
    r = simulate(_case_values[0])
    for event in r['events']:
        blocks = event['blocks']
        self.assertEqual(event['used'] + event['free'], 128)
        self.assertEqual(sum((b['size'] for b in blocks)), event['used'])
        self.assertTrue(all((b['start'] >= 0 and b['start'] + b['size'] <= 128 for b in blocks)))
        self.assertTrue(all((a['start'] + a['size'] <= b['start'] for a, b in zip(blocks, blocks[1:]))))
        self.assertGreaterEqual(event['fragmentation'], 0)
        self.assertLessEqual(event['fragmentation'], 100)
    s = r['summary']
    self.assertEqual(s['allocated'] + s['released'] + s['failed'], 100)


def case_0012(self, _case_values):
    r = simulate(_case_values[0])
    s = r['summary']
    self.assertEqual(s['allocated'] + s['failed'], 100)
    self.assertGreaterEqual(s['collections'], _case_values[1])
    previous = 0
    for event in r['events']:
        blocks = event['blocks']
        ids = {b['id'] for b in blocks}
        self.assertEqual(event['used'] + event['free'], 128)
        self.assertTrue(set(event['roots']).issubset(ids))
        self.assertTrue(all((set(b['refs']).issubset(ids) for b in blocks)))
        self.assertEqual(event['garbage'], sum((b['size'] for b in blocks if not b['reachable'])))
        self.assertGreaterEqual(event['reclaimed'], previous)
        previous = event['reclaimed']
    self.assertEqual(s['reclaimed'], previous)
    self.assertEqual(s['live_objects'], len(r['events'][-1]['blocks']))


def case_0013(self, _case_values):
    blocks = _case_values[0]
    moved = pack(blocks)
    self.assertEqual(moved, _case_values[1])
    self.assertEqual(blocks[0]['start'], 0)
    self.assertEqual(blocks[1]['start'], _case_values[2])
    self.assertEqual(holes(blocks, _case_values[3]), _case_values[4])
    self.assertEqual(memory_stats(blocks, _case_values[5])['fragmentation'], 0)
    self.assertEqual(pack(blocks), 0)


def case_0014(self, _case_values):
    cfg = _case_values[0]
    results = compare(cfg)
    self.assertEqual([item['strategy'] for item in results], _case_values[1])
    for item in results:
        expected = simulate(dict(cfg, strategy=item['strategy']))['summary']
        self.assertEqual(item['summary'], expected)
    self.assertEqual(results, compare(cfg))


def case_0015(self, _case_values):
    cfg = _case_values[0]
    results = compare(cfg)
    self.assertEqual([item['strategy'] for item in results], ['fifo', 'lru', 'optimal', 'clock'])
    for item in results:
        expected = simulate(dict(cfg, strategy=item['strategy']))['summary']
        self.assertEqual(item['summary'], expected)
    self.assertEqual(results, compare(cfg))
    faults = {item['strategy']: item['summary']['faults'] for item in results}
    self.assertEqual(faults['optimal'], min(faults.values()))


def case_0016(self, _case_values):
    blocks = _case_values[0]
    s = memory_stats(blocks, _case_values[1])
    self.assertEqual(s['used'], _case_values[2])
    self.assertEqual(s['free'], _case_values[3])
    self.assertEqual(s['largest_hole'], _case_values[4])
    self.assertEqual(s['fragmentation'], 60.0)
    self.assertEqual(holes(blocks, _case_values[5]), _case_values[6])


def case_0017(self, _case_values):
    r = simulate(_case_values[0])
    s = r['summary']
    self.assertEqual(s['faults'], _case_values[1])
    self.assertEqual(s['hits'], _case_values[2])
    self.assertEqual(s['evictions'], 0)
    self.assertEqual(s['writebacks'], 0)
    self.assertEqual(s['hit_rate'], 75.0)


def case_0018(self, _case_values):
    graph = _case_values[0]
    self.assertEqual(reachable(graph, {0}), set(range(_case_values[1])))
    self.assertEqual(reachable(graph, set()), set())
    self.assertEqual(reachable(graph, _case_values[2]), _case_values[3])
    self.assertEqual(reachable(graph, _case_values[4]), set())


def case_0019(self, _case_values):
    r = simulate(_case_values[0])
    s = r['summary']
    self.assertEqual(s['allocated'], _case_values[1])
    self.assertEqual(s['released'], _case_values[2])
    self.assertEqual(s['failed'], 0)
    self.assertEqual(s['used'], _case_values[3])
    self.assertEqual(s['free'], _case_values[4])
    for event in r['events']:
        self.assertEqual(event['used'], event['step'] % 2)


def case_0020(self, _case_values):
    with self.assertRaises(ValueError):
        config(_case_values[0])


def case_0021(self, _case_values):
    r = simulate(_case_values[0])
    s = r['summary']
    self.assertEqual(s['faults'], _case_values[1])
    self.assertEqual(s['hits'], 0)
    self.assertEqual(s['evictions'], _case_values[2])
    self.assertEqual(s['writebacks'], _case_values[3])
    self.assertTrue(all((e['dirty_victim'] for e in r['events'][1:])))


class ConsolidatedRegression(unittest.TestCase):
    """Original test cases, one independently reported result per scenario."""
    pass

register_cases(ConsolidatedRegression, globals(), Path(__file__).with_name("consolidated_cases.json"))

"""Deterministic educational memory simulators (units, not real memory addresses)."""
from collections import deque
import random

ALLOCATION = ('first', 'best', 'worst', 'next')
PAGING = ('fifo', 'lru', 'optimal', 'clock')
COLLECTION = ('sweep', 'compact', 'generational')
MODES = {'allocation': ALLOCATION, 'paging': PAGING, 'gc': COLLECTION}

def integer(data, key, default, low, high):
    value = data.get(key, default)
    if type(value) is not int or not low <= value <= high:
        raise ValueError(f'{key} must be an integer between {low} and {high}')
    return value

def option(data, key, default, choices):
    value = data.get(key, default)
    if value not in choices:
        raise ValueError(f'Invalid {key}')
    return value

def config(data):
    if not isinstance(data, dict):
        raise ValueError('Expected an object')
    mode = option(data, 'mode', 'allocation', MODES)
    cfg = {
        'mode': mode,
        'strategy': option(data, 'strategy', MODES[mode][0], MODES[mode]),
        'seed': integer(data, 'seed', 7, 0, 2**32-1),
        'steps': integer(data, 'steps', 60, 1, 200),
    }
    if mode == 'allocation':
        cfg.update(capacity=integer(data, 'capacity', 128, 8, 512),
                   max_size=integer(data, 'max_size', 24, 1, 512),
                   release=integer(data, 'release', 35, 0, 100),
                   compact=option(data, 'compact', False, (False, True)))
        if type(cfg['compact']) is not bool:
            raise ValueError('compact must be boolean')
    elif mode == 'paging':
        cfg.update(frames=integer(data, 'frames', 4, 1, 24),
                   pages=integer(data, 'pages', 12, 1, 64),
                   locality=integer(data, 'locality', 80, 0, 100),
                   write=integer(data, 'write', 20, 0, 100),
                   pattern=option(data, 'pattern', 'local', ('local', 'scan', 'random')))
        trace = data.get('trace', [])
        if not isinstance(trace, list) or len(trace) > 200 or any(type(x) is not int or x < 0 or x >= cfg['pages'] for x in trace):
            raise ValueError('Invalid page trace')
        cfg['trace'] = trace
    else:
        cfg.update(capacity=integer(data, 'capacity', 128, 8, 512),
                   max_size=integer(data, 'max_size', 12, 1, 128),
                   interval=integer(data, 'interval', 8, 1, 50),
                   release=integer(data, 'release', 40, 0, 100),
                   major_every=integer(data, 'major_every', 3, 1, 10))
    return cfg

def holes(blocks, capacity):
    result = []
    end = 0
    for block in sorted(blocks, key=lambda b: b['start']):
        if block['start'] > end:
            result.append((end, block['start'] - end))
        end = block['start'] + block['size']
    if end < capacity:
        result.append((end, capacity-end))
    return result

def pack(blocks):
    end = moved = 0
    for block in sorted(blocks, key=lambda b: b['start']):
        if block['start'] != end:
            moved += block['size']
        block['start'] = end
        end += block['size']
    return moved

def snapshot(blocks):
    return [dict(b) for b in sorted(blocks, key=lambda b: b['start'])]

def memory_stats(blocks, capacity):
    gaps = holes(blocks, capacity)
    free = sum(size for _, size in gaps)
    largest = max((size for _, size in gaps), default=0)
    return {'used': capacity-free, 'free': free, 'largest_hole': largest,
            'fragmentation': round(100*(free-largest)/free, 2) if free else 0}

def allocation(c):
    rng = random.Random(c['seed'])
    blocks = []
    events = []
    cursor = 0
    counts = dict(allocated=0, released=0, failed=0, compactions=0, moved=0)
    for step in range(1, c['steps']+1):
        if blocks and rng.randrange(100) < c['release']:
            b = rng.choice(blocks)
            blocks.remove(b)
            counts['released'] += 1
            action = f"Free A{b['id']} ({b['size']} units)"
        else:
            size = rng.randint(1, c['max_size'])
            gaps = holes(blocks, c['capacity'])
            fits = [(a, n) for a, n in gaps if n >= size]
            if not fits and c['compact'] and sum(n for _, n in gaps) >= size:
                counts['moved'] += pack(blocks)
                counts['compactions'] += 1
                cursor = 0
                fits = [(a, n) for a, n in holes(blocks, c['capacity']) if n >= size]
            if fits:
                if c['strategy'] == 'best':
                    start = min(fits, key=lambda h: (h[1], h[0]))[0]
                elif c['strategy'] == 'worst':
                    start = max(fits, key=lambda h: (h[1], -h[0]))[0]
                elif c['strategy'] == 'next':
                    # Search from the cursor within a free extent, then wrap.
                    above = [max(a, cursor) for a, n in fits if a+n-max(a,cursor) >= size]
                    start = min(above) if above else fits[0][0]
                else:
                    start = fits[0][0]
                blocks.append(dict(id=step, start=start, size=size))
                cursor = (start+size) % c['capacity']
                counts['allocated'] += 1
                action = f'Allocate A{step} ({size} units)'
            else:
                counts['failed'] += 1
                action = f'Allocation failed ({size} units)'
        events.append(dict(step=step, action=action, blocks=snapshot(blocks),
                           **memory_stats(blocks,c['capacity'])))
    return dict(config=c, summary={**counts, **memory_stats(blocks,c['capacity'])}, events=events)

def reference_trace(c, rng):
    if c['trace']:
        pages = c['trace']
    elif c['pattern'] == 'scan':
        pages = [i % c['pages'] for i in range(c['steps'])]
    elif c['pattern'] == 'random':
        pages = [rng.randrange(c['pages']) for _ in range(c['steps'])]
    else:
        pages = []
        base = 0
        for i in range(c['steps']):
            if i % 12 == 0:
                base = rng.randrange(c['pages'])
            p = (base+rng.randrange(min(4,c['pages']))) % c['pages'] if rng.randrange(100)<c['locality'] else rng.randrange(c['pages'])
            pages.append(p)
    return [(page, rng.randrange(100)<c['write']) for page in pages]

def paging(c):
    rng = random.Random(c['seed'])
    trace = reference_trace(c,rng)
    slots = [None]*c['frames']
    events = []
    hits = faults = writebacks = evictions = hand = 0
    future = {}
    for i,(page,_) in enumerate(trace):
        future.setdefault(page,deque()).append(i)
    for i,(page,write) in enumerate(trace):
        future[page].popleft()
        slot = next((j for j,b in enumerate(slots) if b is not None and b['page']==page),None)
        victim = None
        dirty_victim = False
        hit = slot is not None
        if hit:
            hits += 1
        else:
            faults += 1
            if None in slots:
                slot = slots.index(None)
                if c['strategy']=='clock':
                    hand = (slot+1)%len(slots)
            elif c['strategy']=='fifo':
                slot = min(range(len(slots)),key=lambda j:slots[j]['loaded'])
            elif c['strategy']=='lru':
                slot = min(range(len(slots)),key=lambda j:slots[j]['last'])
            elif c['strategy']=='optimal':
                slot = max(range(len(slots)),key=lambda j:future[slots[j]['page']][0] if future[slots[j]['page']] else float('inf'))
            else:
                while slots[hand]['ref']:
                    slots[hand]['ref'] = False
                    hand = (hand+1)%len(slots)
                slot = hand
                hand = (hand+1)%len(slots)
            if slots[slot] is not None:
                victim = slots[slot]['page']
                dirty_victim = slots[slot]['dirty']
                evictions += 1
                writebacks += int(dirty_victim)
            slots[slot] = dict(page=page, loaded=i, last=i, dirty=False, ref=True)
        b = slots[slot]
        b['last'] = i
        b['ref'] = True
        b['dirty'] = b['dirty'] or write
        events.append(dict(step=i+1, page=page, write=write, hit=hit, victim=victim,
                           dirty_victim=dirty_victim, hits=hits, faults=faults,
                           action=f"{'Write' if write else 'Read'} P{page}: {'hit' if hit else 'fault'}",
                           frames=[dict(s) if s else None for s in slots]))
    return dict(config=c,summary=dict(hits=hits,faults=faults,evictions=evictions,writebacks=writebacks,
                hit_rate=round(100*hits/len(trace),2)),events=events)

def reachable(objects, roots):
    visited = set()
    stack = list(roots)
    while stack:
        ident = stack.pop()
        if ident in visited or ident not in objects:
            continue
        visited.add(ident)
        stack.extend(objects[ident]['refs'])
    return visited

def garbage_collection(c):
    rng = random.Random(c['seed'])
    objects = {}
    roots = set()
    events = []
    totals = dict(allocated=0, failed=0, collections=0, reclaimed=0, moved=0, promoted=0)
    def collect(major):
        totals['collections'] += 1
        protected = roots | ({i for i,b in objects.items() if b['age']>=2} if not major else set())
        live = reachable(objects,protected)
        removed = set(objects)-live
        for i in removed:
            totals['reclaimed'] += objects.pop(i)['size']
        for b in objects.values():
            b['refs'] = [i for i in b['refs'] if i in objects]
        roots.intersection_update(objects)
        for b in objects.values():
            if b['age']==1:
                totals['promoted'] += 1
            b['age'] += 1
        if c['strategy']!='sweep':
            totals['moved'] += pack(objects.values())
        return len(removed)
    for step in range(1,c['steps']+1):
        action = []
        if roots and rng.randrange(100)<c['release']:
            ident = rng.choice(sorted(roots))
            roots.remove(ident)
            action.append(f'Drop root O{ident}')
        size = rng.randint(1,c['max_size'])
        fits = [(a,n) for a,n in holes(objects.values(),c['capacity']) if n>=size]
        if not fits:
            action.append(f'Pressure: full GC ({collect(True)} objects freed)')
            fits = [(a,n) for a,n in holes(objects.values(),c['capacity']) if n>=size]
        if fits:
            refs = rng.sample(sorted(objects),min(len(objects),rng.randrange(3)))
            objects[step] = dict(id=step,start=fits[0][0],size=size,age=0,refs=refs)
            roots.add(step)
            totals['allocated'] += 1
            action.append(f'New O{step}')
        else:
            totals['failed'] += 1
            action.append('Allocation failed')
        if step%c['interval']==0:
            major = c['strategy']!='generational' or (totals['collections']+1)%c['major_every']==0
            removed = collect(major)
            action.append(f'{"Full" if major else "Minor"} GC: {removed} objects freed')
        live = reachable(objects,roots)
        blocks = [dict(b, refs=list(b['refs']), root=b['id'] in roots, reachable=b['id'] in live) for b in snapshot(objects.values())]
        events.append(dict(step=step,action='; '.join(action),blocks=blocks,roots=sorted(roots),
                           garbage=sum(b['size'] for b in blocks if not b['reachable']),
                           reclaimed=totals['reclaimed'],**memory_stats(blocks,c['capacity'])))
    return dict(config=c,summary={**totals,**memory_stats(objects.values(),c['capacity']),
                                 'live_objects':len(objects),'roots':len(roots),'garbage':events[-1]['garbage']},events=events)

def simulate(data):
    c = config(data)
    return {'allocation':allocation,'paging':paging,'gc':garbage_collection}[c['mode']](c)

def compare(data):
    c = config(data)
    return [{'strategy':name,'summary':simulate(dict(c,strategy=name))['summary']} for name in MODES[c['mode']]]

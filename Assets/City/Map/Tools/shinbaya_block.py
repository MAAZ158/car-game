"""shinbaya_buildings.json v2: lamps, small hanging signs, neon colours, the station's level pad and the lattice tower's plot. Run by the map Claude in chat, after shinbaya_layout.py."""
import json, os, random, numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from shapely.strtree import STRtree
random.seed(5); H = os.path.dirname(os.path.abspath(__file__)); G = H + '/../Data/'
D = json.load(open(G + 'shinbaya_buildings.json')); R = json.load(open(G + 'roads.json'))['roads']; M = json.load(open(G + 'markers.json')); K = D['kit']
C = np.array([M['scramble_ring']['center'][0], M['scramble_ring']['center'][2]])
def rect(c, f, w, d): c, f = np.array(c), np.array(f); r = np.array([-f[1], f[0]]); return Polygon([c + r * i * w / 2 + f * j * d / 2 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
shape = lambda b: rect((b[1], b[3]), (b[4], b[5]), *K[b[0]][:2])
# ---- lattice tower: level plot beside the main street sb_002, cars drive through between its legs
a = np.radians(67.5); L = dict(x=1692, z=2300, fx=round(float(np.cos(a)), 4), fz=round(float(np.sin(a)), 4), size=150); LP = rect((L['x'], L['z']), (L['fx'], L['fz']), 150, 150)
gone = [b for b in D['buildings'] if shape(b).distance(LP) < 1]; D['buildings'] = [b for b in D['buildings'] if b not in gone]; D['landmark'] = L; print('removed for the lattice tower', [b[0] for b in gone])
for b in D['buildings']:                                                      # the station 10 back, so the sky tower's corner is clear of its driving lane
    if b[0] == 'Shin_Station': b[1] = round(b[1] - b[4] * 10, 2); b[3] = round(b[3] - b[5] * 10, 2)
B = [shape(b) for b in D['buildings']]; T = STRtree(B)
# ---- roofs over doors and screens reach 4.3 past the front (above 18 studs): none may poke into a neighbour round the corner
front = lambda b: rect(np.array([b[1], b[3]]) + np.array(b[4:6]) * (K[b[0]][1] / 2 + 2.2), b[4:6], K[b[0]][0], 4.2)
size = lambda b: K[b[0]][0] * K[b[0]][1]; out = set(); moved = 0
for i, b in enumerate(D['buildings']):
    F = front(b)
    for j in T.query(F):
        if j == i or i in out or j in out or B[j].intersection(F).area < .4: continue
        k = i if size(b) < size(D['buildings'][j]) else int(j); q = D['buildings'][k]; f = np.array(q[4:6]); side = np.array([-f[1], f[0]]); done = False   # the smaller one gives way: up to 5 aside or back, else it goes
        for d_ in (1.5, 3, 5):
            for v in (side, -side, -f):
                t = list(q); t[1], t[3] = round(q[1] + v[0] * d_, 2), round(q[3] + v[1] * d_, 2); P = shape(t); FP = front(t)
                if all(B[n].distance(P) >= 1 and B[n].intersection(FP).area < .4 and front(D['buildings'][n]).intersection(P).area < .4 for n in T.query(P.buffer(12)) if n != k and n not in out) and LP.distance(P) > 1: done = True; break
            if done: break
        if done: D['buildings'][k] = t; B[k] = P; T = STRtree(B); moved += 1
        else: out.add(k)
D['buildings'] = [b for i, b in enumerate(D['buildings']) if i not in out]; B = [shape(b) for b in D['buildings']]; T = STRtree(B)
print('roofs into neighbours: moved', moved, 'removed', len(out), 'left', sum(B[j].intersection(front(b)).area > .4 for i, b in enumerate(D['buildings']) for j in T.query(front(b)) if j != i))
# ---- neon colours: two per building, never the same pair as a close neighbour
COL = [[255, 45, 149], [24, 224, 255], [255, 200, 50], [157, 75, 255], [56, 255, 156], [255, 90, 54], [74, 125, 255]]
PAIR = [(0, 1), (1, 0), (3, 1), (2, 0), (4, 3), (5, 2), (6, 0), (1, 3), (0, 2), (3, 0), (6, 1), (5, 1)]; used = {}
for i, b in enumerate(D['buildings']):
    near = {used[j] for j in T.query(B[i].buffer(45)) if j in used and j != i}; used[i] = random.choice([p for p in range(len(PAIR)) if p not in near] or range(len(PAIR)))
D['colours'], D['pairs'] = COL, PAIR
# building row: model, x, y, z, look x, look z, drop, version, pair, signs [[banner, height of its middle, scale, board colour, letter colour], ...]
BOARD = dict(red=[230, 15, 13], blue=[10, 107, 242], white=[255, 242, 224], yellow=[255, 194, 26], pink=[255, 56, 148], green=[20, 158, 56], black=[8, 8, 9])
SKIN = [('red', 'white'), ('blue', 'white'), ('yellow', 'red'), ('pink', 'white'), ('green', 'white'), ('white', 'black')]; rows, signs = [], 0
for i, b in enumerate(D['buildings']):
    s = []
    if b[0] in ('Shin_SlimShops', 'Shin_NeonShops') and random.random() < .7:
        h, top, last = 22 + random.uniform(0, 5), (58 if 'Slim' in b[0] else 80), None
        while h < top - 14 and len(s) < 3:
            t = random.choice([v for v in ('tall', 'tall', 'square', 'round') if v != last or v == 'tall']); v, k, hi = {'tall': (random.choice((1, 2, 3)), .44, 30), 'square': (random.choice((6, 7, 8, 9, 10)), .6, 6), 'round': (random.choice((11, 12, 13)), .5, 7.5)}[t]
            n = 1 if t == 'tall' else 3
            for _ in range(n):
                s.append([v, round(h + hi * k / 2, 2), k, *random.choice(SKIN)]); h += hi * k + .4
                if t != 'tall': v = v + 1 if v + 1 in ((7, 8, 9, 10) if t == 'square' else (12, 13)) else v
            h += 3; last = t
            if n == 3: break
    signs += len(s); rows.append([*b, used[i], s])
D['buildings'] = rows; D['boards'] = BOARD
# ---- street lamps behind the kerb of every street from 48 wide, on alternating sides
ln = lambda r: LineString([(p[0], p[2]) for p in r['points']] + ([(r['points'][0][0], r['points'][0][2])] if r['closed'] else []))
near = [r for r in R if r['id'].startswith('sb_')]; road = unary_union([ln(r).buffer(r['width'] / 2 + 1.5) for r in near if r['mode'] == 'ground']); allB = unary_union(B); lots = unary_union([Point(p['pos'][0], p['pos'][2]).buffer(75) for p in M['dealership_plots'] if p['district'] == 'Shinbaya'])
lamps = []
for r in near:
    if r['mode'] != 'ground' or r['width'] < 48: continue
    p = np.array(r['points']); seg = np.hypot(*np.diff(p[:, [0, 2]], axis=0).T); cs = np.r_[0, np.cumsum(seg)]; n = int(cs[-1] // 95)
    for i in range(n):
        s = (i + .5) * cs[-1] / n; q = np.array([np.interp(s, cs, p[:, j]) for j in range(3)]); e = np.array([np.interp(min(s + 4, cs[-1]), cs, p[:, j]) for j in range(3)]) - np.array([np.interp(max(s - 4, 0), cs, p[:, j]) for j in range(3)]); t = e[[0, 2]] / np.hypot(e[0], e[2])
        for side in ((1, -1) if i % 2 else (-1, 1)):
            nrm = np.array([-t[1], t[0]]) * side; c = q[[0, 2]] + nrm * (r['width'] / 2 + 3); P = Point(c)
            if road.distance(P) > 0 and allB.distance(P) > 1.2 and lots.distance(P) > 0 and LP.distance(P) > 2 and all(np.hypot(c[0] - l[0], c[1] - l[2]) > 45 for l in lamps) and max(abs(c - C)) > 116:
                lamps.append([round(float(c[0]), 1), round(float(q[1]), 2), round(float(c[1]), 1), round(float(-nrm[0]), 3), round(float(-nrm[1]), 3)]); break
D['plaza'] = [M['scramble_plaza']['center'][0], M['scramble_plaza']['center'][1], M['scramble_plaza']['center'][2], M['scramble_plaza']['size'][0]]; D['lamps'] = lamps; D['version'] = 'v2'; D['centre'] = C.tolist()
D['note'] = D['note'].split(' v2:')[0] + ' v2: rows are model, x, y, z, look x, look z, drop, version, pair, signs; lamps x, y, z, arm x, arm z.'
json.dump(D, open(G + 'shinbaya_buildings.json', 'w'), separators=(',', ':'))
from collections import Counter
q = [b for b in rows if np.hypot(b[1] - C[0], b[3] - C[1]) < 600]; print('all', len(rows), 'signs', signs, 'lamps', len(lamps), 'KB', os.path.getsize(G + 'shinbaya_buildings.json') // 1024)
print('test block', len(q), Counter(b[0] for b in q), 'signs', sum(len(b[9]) for b in q), 'lamps', sum(np.hypot(l[0] - C[0], l[2] - C[1]) < 600 for l in lamps))

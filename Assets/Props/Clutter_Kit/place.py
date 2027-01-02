# Where the clutter stands. Nothing on a road, in a lane, in a house, on another thing. -> Data/shinbaya_clutter.json. Names as in the kit.
import json, math, random, collections, os
from shapely.geometry import Polygon, LineString, Point
D = '/home/claude/car-game/Assets/City/Map/Data/'; J = lambda f: json.load(open(D + f)); RD = J('roads.json')['roads']; B = J('shinbaya_buildings.json'); PL = J('shinbaya_places.json'); LN = J('shinbaya_lanes.json'); RA = J('shinbaya_rail.json'); ST = J('shinbaya_streets.json')['items']; R = random.Random(21)
SZ = {'Shin_SlimShops': (26, 38), 'Shin_NeonShops': (34, 46), 'Shin_NeonCorner': (44, 44), 'Shin_Hotel': (46, 46), 'Shin_Office': (60, 56), 'Shin_NeonTower': (64, 64), 'Shin_GlassTower': (80, 80)}; gone = [(g[1], g[2]) for g in RA['gone']]
def rect(x, z, lx, lz, w, l): rx, rz = -lz, lx; return Polygon([(x + rx * a * w / 2 + lx * b * l / 2, z + rz * a * w / 2 + lz * b * l / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
near = lambda p, q=(600, -400, 2900, 2300): q[0] < p[0] < q[2] and q[1] < p[1] < q[3]
G = collections.defaultdict(list)
def cells(p): x0, z0, x1, z1 = p.bounds; return [(i, j) for i in range(int(x0 // 64), int(x1 // 64) + 1) for j in range(int(z0 // 64), int(z1 // 64) + 1)]
def take(p): [G[c].append(p) for c in cells(p)]
def free(p): return not any(q.intersects(p) for c in cells(p) for q in G.get(c, []))
line = {}
for r in RD:
    P = [(p[0], p[2]) for p in r['points']] + ([(r['points'][0][0], r['points'][0][2])] if r.get('closed') else [])
    if not r['id'].startswith('sb_') and not any(near(p) for p in P): continue
    line[r['id']] = LineString(P)
    if r['mode'] in ('ground', 'bridge'):
        for a, b in zip(P, P[1:]): take(LineString([a, b]).buffer(r['width'] / 2 + .3, cap_style=1))
for l in LN['lanes']: [take(LineString([a, b]).buffer(11, cap_style=1)) for a, b in zip(l['p'], l['p'][1:])]
take(rect(1979.2, 1108.3, 0, 1, 230, 230)); H = []
for b in B['buildings']:
    w, d = SZ.get(b[0], (100, 100))
    if any(math.hypot(b[1] - g[0], b[3] - g[1]) < 3 for g in gone): continue
    take(rect(b[1], b[3], b[4], b[5], w - .4, d - .4)); H.append(b) if b[0] in SZ else None
for q in PL['items']: take(Point(q[1], q[2]).buffer(3.2 if not q[0].startswith(('Shin_', 'Traffic', 'Cart')) else 12))
for q in B['lamps']: take(Point(q[0], q[2]).buffer(2.2))
rail = LineString([(p[0], p[2]) for p in RA['line']]); up_ = [line[r['id']] for r in RD if r['mode'] == 'elevated' and r['id'] in line] + [rail]; L_ = 0
for at, offs in RA['supports']: p, q = rail.interpolate(at), rail.interpolate(at + 1); dx, dz = q.x - p.x, q.y - p.y; [take(Point(p.x - dz * o, p.y + dx * o).buffer(6)) for o in offs]
blades = []
for b in H: w, d = SZ[b[0]]; nx, nz = b[4], b[5]; e = w / 2 - 1.5; take_ = (b[1] + nx * (d / 2 + 2.6) + nz * e, b[3] + nz * (d / 2 + 2.6) - nx * e); blades.append(take_)
BG = collections.defaultdict(list); [BG[int(x // 64), int(z // 64)].append((x, z)) for x, z in blades]
def blade_near(x, z, r): return any(math.hypot(x - a, z - c) < r for i in (-1, 0, 1) for j in (-1, 0, 1) for a, c in BG.get((int(x // 64) + i, int(z // 64) + j), []))
out = []; n = collections.Counter()
def add(k, x, y, z, lx, lz, *more): out.append([k, round(x, 1), None if y is None else round(y, 1), round(z, 1), round(lx, 3), round(lz, 3), *more]); n[k.rsplit('_', 1)[0] if k[-1].isdigit() else k] += 1
sb = [(r['id'], [tuple(p[:3]) for p in r['points']] + ([tuple(r['points'][0][:3])] if r.get('closed') else []), r['width']) for r in RD if r['id'].startswith('sb_')]
def sample(P):
    o = []
    for a, b in zip(P, P[1:]):
        L = math.hypot(b[0] - a[0], b[2] - a[2]); [o.append((a[0] + (b[0] - a[0]) * k / L, a[1] + (b[1] - a[1]) * k / L, a[2] + (b[2] - a[2]) * k / L, (b[0] - a[0]) / L, (b[2] - a[2]) / L)) for k in range(int(L))]
    return o
S_ = {i: (sample(P), w) for i, P, w in sb}
# 1. signals where two streets of 48 or more cross. One for each way in, on the far side, on the driver's left; the arm reaches over the road
big = [(i, w) for i, P, w in sb if w >= 48]; done = []; num = 0
for a, (i, wi) in enumerate(big):
    for j, wj in big[a + 1:]:
        X = line[i].intersection(line[j]); X = [X] if X.geom_type == 'Point' else list(getattr(X, 'geoms', []))
        for p in X:
            if p.geom_type != 'Point' or math.hypot(p.x - 1979, p.y - 1108) < 190 or any(math.hypot(p.x - q[0], p.y - q[1]) < 150 for q in done): continue
            got = []
            for ph, (id_, w, ow) in enumerate(((i, wi, wj), (j, wj, wi))):
                S = S_[id_][0]; k = min(range(len(S)), key=lambda k: (S[k][0] - p.x) ** 2 + (S[k][2] - p.y) ** 2)
                for sg in (1, -1):
                    if not 0 <= k - sg * 60 < len(S): continue  # nobody comes from there
                    dx, dz = S[k][3] * sg, S[k][4] * sg
                    for more in (4, 8, 13, 19):
                        x, z = p.x + dx * (ow / 2 + more) + dz * (w / 2 + 2), p.y + dz * (ow / 2 + more) - dx * (w / 2 + 2); q = rect(x, z, dx, dz, 1.6, 1.6)
                        if free(q): got.append(('Signal', x, S[k][1], z, -dx, -dz, ph, num % 24)); take(q.buffer(1)); break
            if len(got) >= 2: [add(*g) for g in got]; done.append((p.x, p.y)); num += 7
# 2. poles on one side, 70 to 95 apart, wires from one to the next; a wire across to a house
for id_, P, w in sb:
    if w > 50 or line[id_].length < 120: continue
    S = S_[id_][0]; best = None
    for side in (1, -1):
        got = []; k = R.randint(8, 20); last = None
        while k < len(S) - 6:
            hit = None
            for dk in range(0, 26):
                if k + dk >= len(S) - 6: break
                s = S[k + dk]; x, z = s[0] - s[4] * side * (w / 2 + 1.7), s[2] + s[3] * side * (w / 2 + 1.7)
                if free(rect(x, z, s[3], s[4], 1.3, 1.3)) and not blade_near(x, z, 3.4) and min(q.distance(Point(x, z)) for q in up_) > 42: hit = (k + dk, x, s[1], z, s[4] * side, -s[3] * side); break
            if hit: got.append(hit); k = hit[0] + R.randint(70, 82)
            else: k += 26
        if best is None or len(got) > len(best): best = got
    prev = None
    for c, (k, x, y, z, lx, lz) in enumerate(best):
        kind = (c + len(id_)) % 3 + 1; add('Pole_%d' % kind, x, y, z, lx, lz); take(rect(x, z, lx, lz, 2.4, 2.4))
        if prev and 50 < math.hypot(x - prev[0], z - prev[2]) < 125 and not LineString([(x, z), (prev[0], prev[2])]).crosses(rail):
            e1, e2 = prev[:3], (x, y, z); tx, ty = e2[0] - e1[0], -(e2[2] - e1[2])
            if ty * lx - tx * -lz <= 0: e1, e2 = e2, e1  # so that the wires hang on the side of the road
            add('Wires', *e1, lx, lz, *(round(v, 1) for v in e2))
        prev = (x, y, z, lx, lz)
        if w < 40 and c % 2 == 0: t = R.uniform(-.25, .25); add('House', x, y, z, lx * math.cos(t) - lz * math.sin(t), lx * math.sin(t) + lz * math.cos(t))
# 3. railings on the kerb: runs of 3 to 6 on the wider streets, seldom in the small ones
for id_, P, w in sb:
    S = S_[id_][0]
    for side in (1, -1):
        k = R.randint(30, 90)
        while k < len(S) - 30:
            m = R.randint(1, 2)
            for c in range(m):  # one piece = three railings, 22.9 long
                j = int(k + c * 24)
                if j >= len(S) - 30: break
                s = S[j]; x, z = s[0] - s[4] * side * (w / 2 + 1.6), s[2] + s[3] * side * (w / 2 + 1.6); q = rect(x, z, s[4], -s[3], 22.9, .5)
                if free(q): add('Railing', x, s[1], z, s[4] * side, -s[3] * side); take(q)
            k += m * 24 + (R.randint(70, 170) if w > 40 else R.randint(260, 480))
# 4. lit alleys: five busy small streets with lanterns across; the others stay quiet
busy = []
for id_, P, w in sb:
    if w == 28 and 240 < line[id_].length < 700: c = sum(1 for b in H if b[0] in ('Shin_SlimShops', 'Shin_NeonShops') and line[id_].distance(Point(b[1] + b[4] * 21, b[3] + b[5] * 21)) < 24); busy.append((c / line[id_].length, id_))
pick = []
for c, id_ in sorted(busy, reverse=True):
    if len(pick) < 6 and all(line[id_].distance(line[o]) > 130 for o in pick): pick.append(id_)
for id_ in pick:
    S = S_[id_][0]
    for c, k in enumerate(range(30, len(S) - 30, 38)):
        s = S[k]
        if min(q.distance(Point(s[0], s[2])) for q in up_) > 30: add('Lanterns_Row_%d' % (c % 2 + 1), s[0], s[1], s[2], s[3], s[4])
# 5. before the houses: boards and flags across to the pavement, the rest along the wall
WALL = {'Plants_1': (7.2, 1.6, .9), 'Plants_2': (4, 2.6, 1.4), 'Crates': (7.4, 1.5, .85), 'Bags': (7.6, 2.6, 1.4), 'Bins': (6, 2, 1.1), 'Cabinet': (4.4, 2, 1.1), 'Bikes_3': (6.6, 2, 1.3)}; OUTW = {'Board': (2.3, 1.2, 1.35), 'Flag': (2.5, .8, 1.5)}
pubs = [line[i] for i in pick]
for b in H:
    w, d = SZ[b[0]]; nx, nz = b[4], b[5]; fx, fz = b[1] + nx * d / 2, b[3] + nz * d / 2; rx, rz = nz, -nx; lively = any(q.distance(Point(fx, fz)) < 26 for q in pubs)
    at = lambda u, o: (fx + rx * u + nx * o, fz + rz * u + nz * o)
    if b[0] in ('Shin_SlimShops', 'Shin_NeonShops', 'Shin_NeonCorner') and R.random() < (.9 if lively else .30): x, z = at(-w / 2 + .7, 0); add('Lantern_%d' % R.randint(1, 4), x, b[2], z, nx, nz)
    want = (['Board', 'Flag'] if lively else []) + R.sample(['Board', 'Board', 'Flag', 'Plants_1', 'Plants_1', 'Plants_2', 'Crates', 'Crates', 'Bags', 'Bins', 'Cabinet', 'Bikes_3', 'Bikes_3', None, None, None, None, None], 2)
    for k in want:
        if not k: continue
        for _ in range(7):
            o_ = k in OUTW; a, c, o = (OUTW if o_ else WALL)[k]
            if a > w - 2: break
            u = R.uniform(-w / 2 + (1 if o_ else a / 2), w / 2 - 2.6 - (1 if o_ else a / 2)); x, z = at(u, o + .1); q = rect(x, z, nx, nz, c if o_ else a, a if o_ else c)
            if free(q): take(q); add(k + ('_%d' % R.randint(1, 6) if o_ else ''), x, b[2], z, *((rx, rz) if o_ else (nx, nz))); break
    if R.random() < .12:  # a row of bicycles where there is room
        k = R.choice(('Bikes_1', 'Bikes_2')); a = 6.5 if k[-1] == '1' else 10; x, z = at(R.uniform(-w / 2 + a / 2, w / 2 - a / 2) if a < w else 0, 4.1); q = rect(x, z, nx, nz, a, 7.2)
        if free(q): take(q); add(k, x, b[2], z, nx, nz)
# 6. no-parking signs at the mouths of small streets, steam from the road
for id_, P, w in sb:
    S = S_[id_][0]
    if w > 40 or len(S) < 150: continue
    for k, sg in ((34, 1), (len(S) - 34, -1)):
        s = S[k]; dx, dz = s[3] * sg, s[4] * sg; x, z = s[0] + dz * (w / 2 + 1.5), s[2] - dx * (w / 2 + 1.5); q = rect(x, z, dx, dz, 1.2, 1)
        if free(q): add('Sign_NoParking', x, s[1], z, -dx, -dz); take(q)
for id_ in pick + [i for i, P, w in sb if w == 28 and i not in pick][::7]:
    S = S_[id_][0]; k = R.randint(40, max(41, len(S) - 40)); s = S[min(k, len(S) - 1)]; sd = R.choice((-1, 1)); add('Steam', s[0] - s[4] * sd * 8, s[1], s[2] + s[3] * sd * 8, 0, 1)
for q in out:
    if q[0] == 'Wires': q[4] = q[5] = 0
    elif q[0] != 'Railing': q[4], q[5] = round(q[4], 2), round(q[5], 2)
json.dump({'note': 'Made by Street clutter place.py. name, x, height, z, front x, z; Wires: then x, y, z of the other pole; Signal: then phase and start in s', 'items': out}, open(D + 'shinbaya_clutter.json', 'w'), separators=(',', ':')); print(len(out), dict(n), 'crossings', len(done), 'lit alleys', pick, os.path.getsize(D + 'shinbaya_clutter.json'))

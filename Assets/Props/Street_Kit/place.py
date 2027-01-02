# Where the sheets lie: every sb_ street and every lane of Shinbaya. Paint first, then wear; nothing overlaps, every sheet lies inside its street. -> Data/shinbaya_streets.json
import json, math, random
from shapely.geometry import Polygon, LineString, Point
from shapely.strtree import STRtree
D = '/home/claude/car-game/Assets/City/Map/Data/'; RD = json.load(open(D + 'roads.json'))['roads']; LN = json.load(open(D + 'shinbaya_lanes.json')); R = random.Random(11)
ground = [r for r in RD if r['mode'] == 'ground']; line = {r['id']: LineString([(p[0], p[2]) for p in r['points']] + ([(r['points'][0][0], r['points'][0][2])] if r.get('closed') else [])) for r in ground}
sb = [(r['id'], [(p[0], p[1], p[2]) for p in r['points']] + ([tuple(r['points'][0])] if r.get('closed') else []), r['width']) for r in ground if r['id'].startswith('sb_')]; lanes = [(l['id'], [(p[0], None, p[1]) for p in l['p']], 20) for l in LN['lanes']]
CX, CZ = 1979.2, 1108.3; plaza = Polygon([(CX - 104, CZ - 104), (CX + 104, CZ - 104), (CX + 104, CZ + 104), (CX - 104, CZ + 104)])
def sample(P):
    out = []
    for a, b in zip(P, P[1:]):
        L = math.hypot(b[0] - a[0], b[2] - a[2])
        for k in range(int(L)): t = k / L; out.append((a[0] + (b[0] - a[0]) * t, None if a[1] is None else a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t, (b[0] - a[0]) / L, (b[2] - a[2]) / L))
    return out
def rect(x, z, dx, dz, w, l): rx, rz = -dz, dx; return Polygon([(x + rx * a * w / 2 + dx * b * l / 2, z + rz * a * w / 2 + dz * b * l / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
grid = {}
def cells(p): x0, z0, x1, z1 = p.bounds; return [(i, j) for i in range(int(x0 // 64), int(x1 // 64) + 1) for j in range(int(z0 // 64), int(z1 // 64) + 1)]
def free(p): return not p.intersects(plaza) and not any(q.intersects(p) for c in cells(p) for q in grid.get(c, []))
def take(p): [grid.setdefault(c, []).append(p) for c in cells(p)]
out = []; n = {}
def add(kind, x, y, z, dx, dz, sc): out.append([kind, round(x, 1), None if y is None else round(y, 1), round(z, 1), round(dx, 3), round(dz, 3), sc]); n[kind.split('_')[0]] = n.get(kind.split('_')[0], 0) + 1
# 1. paint. Cars drive on the left; the word stands before the stop line, upright for the driver
for id_, P, w in sb:
    S = sample(P); wider = [r for r in ground if r['id'] != id_ and r['width'] > w and line[r['id']].distance(LineString([(p[0], p[2]) for p in P])) < r['width'] / 2 + 8]; gap = [min([line[r['id']].distance(Point(s[0], s[2])) - r['width'] / 2 for r in wider] or [1e9]) for s in S]
    for k in range(1, len(S)):
        if (gap[k - 1] > 4) != (gap[k] > 4):
            sg = 1 if gap[k] < gap[k - 1] else -1; k2 = k - sg * 12
            if not 0 <= k2 < len(S): continue
            s = S[k2]; dx, dz = s[3] * sg, s[4] * sg; lx, lz = dz, -dx; x, z = s[0] + lx * w / 4, s[2] + lz * w / 4; sc = 1.15 if w < 40 else 1.4; p = rect(x, z, dx, dz, 4.6 * sc + 1, 12.6 * sc + 1)
            if S[k][3] * s[3] + S[k][4] * s[4] > .97 and free(p): add('Tomare', x, s[1], z, dx, dz, sc); take(p)
    step = 420 if w > 40 else 560
    for k in range(90, len(S) - 60, step):
        for sg in (1, -1):
            s = S[k + sg * 15]; dx, dz = s[3] * sg, s[4] * sg; x, z = s[0] + dz * w / 4, s[2] - dx * w / 4; sc = 1 if w < 40 else 1.3; p = rect(x, z, dx, dz, 5 * sc + 1, 10 * sc + 1)
            if free(p) and gap[k] > 40: add('Speed40' if w > 40 else 'Speed30', x, s[1], z, dx, dz, sc); take(p)
    if w >= 64:
        for end, sg in ((len(S) - 70, 1), (70, -1)):
            if 0 <= end < len(S): s = S[end]; dx, dz = s[3] * sg, s[4] * sg; x, z = s[0] + dz * 16, s[2] - dx * 16; p = rect(x, z, dx, dz, 5, 16); (add('Arrow', x, s[1], z, dx, dz, 1.3), take(p)) if free(p) else None
    if w > 40:  # broken middle line, 15 long, 20 apart, not where a street of the same kind crosses
        for k in range(20, len(S) - 20, 35):
            s = S[k]; q = rect(s[0], s[2], s[3], s[4], .5, 15)
            if gap[k] > 14 and not q.intersects(plaza) and all(line[o[0]].distance(Point(s[0], s[2])) > o[2] / 2 + 6 for o in sb if o[0] != id_): add('Dash', s[0], s[1], s[2], s[3], s[4], 1)
# 2. wear
last = None
def pick(kind, m):
    global last
    i = R.choice([i for i in range(1, m + 1) if i != last]); last = i; return '%s_%d' % (kind, i)
for id_, P, w in sb + lanes:
    S = sample(P); ln = LineString([(p[0], p[2]) for p in P]); body = ln.buffer(w / 2 - .6, cap_style=2, join_style=2); cols, sc = {20: ((0,), .8), 28: ((0,), 1.1), 48: ((-11.8, 11.8), 1), 64: ((-15.5, 15.5), 1.25)}[w]
    for c in cols:
        k = R.uniform(4, 20)
        while k < len(S):
            s = S[int(k)]; done = False; sg = R.choice((-1, 1))
            for kind, L, m in (('Long', 44, 10), ('Short', 20, 6)):
                j = int(k + L * sc / 2)
                if j >= len(S): continue
                s = S[j]; x, z = s[0] - s[4] * c, s[2] + s[3] * c; p = rect(x, z, s[3], s[4], 22 * sc, L * sc)
                if body.contains(p) and free(p): add(pick(kind, m), x, s[1], z, s[3] * sg, s[4] * sg, sc); take(p); k += L * sc + R.choice((1, 2, 4, 9)); done = True; break
            if not done: k += 7
json.dump({'note': 'Made by Tools/street/place.py. sheet, x, height of the street (null: look for it), z, direction x, z, scale', 'items': out}, open(D + 'shinbaya_streets.json', 'w'), separators=(',', ':')); import os; print(len(out), n, os.path.getsize(D + 'shinbaya_streets.json'))

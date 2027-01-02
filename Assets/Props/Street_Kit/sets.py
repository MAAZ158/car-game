# Sheets of road wear, made once and used many times: 10 long (22 x 44 studs), 6 short (22 x 20), a grate, four paintings. Quads with the Road_Wear picture; lanes first, so the rest lies over them.
import json, random, math
CELL = json.load(open('/home/claude/street/cells.json')); S = 2048
SIZE = {'patch0': (6.5, 8.7), 'patch1': (10, 7.5), 'patch2': (6, 6), 'trench': (4.4, 20), 'lane': (3.4, 21), 'crack0': (5.5, 10), 'crack1': (7, 11.6), 'sealed': (8, 8), 'mesh': (6.5, 6.5), 'cover0': (2.5, 2.5), 'cover1': (2.5, 2.5), 'valve': (1.2, 1.2), 'grate': (2.6, 1.3), 'stain0': (4.4, 4.4), 'stain1': (4, 4), 'puddle0': (9, 5.3), 'puddle1': (8.5, 6.4), 'puddle2': (5.5, 5.5), 'tomare': (4.6, 12.6), 'n30': (5, 10), 'n40': (5, 10), 'arrow': (2.8, 11.2), 'zig': (3.2, 8)}
TURN = {'patch0', 'patch1', 'patch2', 'sealed', 'mesh', 'stain0', 'stain1', 'puddle0', 'puddle1', 'puddle2', 'cover0', 'cover1', 'crack0', 'crack1'}
def quad(key, r, f, turn=0, sc=1, up=0.0, sz=None):  # r to the right, f forward -> corners (r, f, up) and uv, turned by quarter turns
    w, h = sz or SIZE[key]; w, h = w * sc, h * sc; x, y, cw, ch = CELL[key]; e = 1.5; uv = [((x + e) / S, 1 - (y + ch - e) / S), ((x + cw - e) / S, 1 - (y + ch - e) / S), ((x + cw - e) / S, 1 - (y + e) / S), ((x + e) / S, 1 - (y + e) / S)]; a = turn * math.pi / 2; c, s = round(math.cos(a)), round(math.sin(a)); P = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
    return [(r + p * c - q * s, f + p * s + q * c, up) for p, q in P], uv
MIX = [['patch0', 'patch2', 'crack0', 'crack1', 'cover0', 'stain0', 'sealed', 'valve'], ['trench', 'patch1', 'crack1', 'mesh', 'valve', 'cover1', 'stain1'], ['patch1', 'patch0', 'mesh', 'puddle2', 'crack0', 'cover0', 'valve'], ['crack0', 'crack1', 'crack0', 'sealed', 'sealed', 'patch2', 'valve', 'cover1'], ['patch2', 'patch2', 'puddle0', 'cover1', 'stain1', 'crack0', 'crack1'], ['trench', 'patch2', 'stain0', 'cover0', 'crack1', 'sealed'], ['patch0', 'patch1', 'patch2', 'sealed', 'valve', 'crack0', 'cover1'], ['mesh', 'mesh', 'puddle1', 'crack1', 'cover1', 'patch0', 'stain0'], ['sealed', 'sealed', 'sealed', 'stain1', 'cover0', 'valve', 'crack1', 'patch0'], ['patch1', 'trench', 'crack0', 'stain0', 'stain1', 'valve', 'cover0']]
MIXS = [['patch0', 'cover1', 'valve', 'stain0'], ['crack1', 'valve', 'patch2'], ['mesh', 'stain0', 'crack0', 'cover0'], ['puddle0', 'cover0', 'sealed'], ['sealed', 'stain1', 'patch2', 'valve'], ['patch2', 'crack0', 'cover1', 'mesh']]
def compose(mix, W, L, seed, lanes):
    R = random.Random(seed); Q = []; boxes = []
    if lanes:
        j = R.uniform(-.5, .5)
        for side in (-1, 1): [Q.append(quad('lane', side * 2.7 + j, f, 2 * (k % 2), up=0, sz=(3.4, L / 2 + 4))) for k, f in enumerate((-L / 4 + .0, L / 4 - .0))]
    for key in sorted(mix, key=lambda k: -SIZE[k][0] * SIZE[k][1]):
        for _ in range(400):
            t = R.randrange(4) if key in TURN else R.choice([0, 2]); w, h = SIZE[key] if t % 2 == 0 else SIZE[key][::-1]
            if w > W or h > L: continue
            r, f = R.uniform(-(W - w) / 2, (W - w) / 2), R.uniform(-(L - h) / 2, (L - h) / 2)
            if all(abs(r - b[0]) > (w + b[2]) / 2 + .4 or abs(f - b[1]) > (h + b[3]) / 2 + .6 for b in boxes): boxes.append((r, f, w, h)); Q.append(quad(key, r, f, t, up=.012)); break
        else: raise SystemExit('no room ' + key)
    return Q
SETS = {'Long_%d' % (i + 1): compose(m, 22, 44, i + 5, True) for i, m in enumerate(MIX)} | {'Short_%d' % (i + 1): compose(m, 22, 20, i + 50, False) for i, m in enumerate(MIXS)} | {'Grate': [quad('grate', 0, 0, 1)], 'Tomare': [quad('tomare', 0, 0)], 'Speed30': [quad('n30', 0, 0)], 'Speed40': [quad('n40', 0, 0)], 'Arrow': [quad('arrow', 0, 0)]}

TACTILE = {'Tactile_%d' % L: L for L in (8, 16, 32, 64)}  # one slab wide (1.07), L long, the picture repeats

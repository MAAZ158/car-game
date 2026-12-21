# Checks of one built prop (README "Checks"). blender -b Blender/<Prop>[_V<n>][_LOD].blend --python checks.py -- <prop folder> <variant> [lod]
# "CHECK ok" = passed, "CHECK warn" = look at it, "STOP" = failed: then RESULT FAIL and exit code 1. Files: Textures/ and Build/ as they are now.
import bpy, bmesh, numpy as np, os, sys, json, re, glob
from mathutils.bvhtree import BVHTree
ARG = sys.argv[sys.argv.index("--")+1:]; ROOT = os.path.abspath(ARG[0]); PROP = os.path.basename(ROOT); P = json.load(open(os.path.join(ROOT, "prop.json"), encoding="utf8"))
PIPE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(os.path.dirname(PIPE))); ST = .28
# car brands: the car checks' list (one list for both factories); street furniture and lighting makers added here
CAR = re.search(rb'BRANDS = b"([^"]*)"', open(os.path.join(REPO, "Assets", "Cars", "_Pipeline", "checks.py"), "rb").read()).group(1).decode().split()
BRANDS = CAR+"philips signify osram ledvance cree acuity holophane schreder zumtobel thorn valmont hapco sternberg panasonic toshiba iwasaki".split()
bad = []
def ok(name, good, text, warn=False):
    print(("CHECK ok  " if good else "CHECK warn" if warn else "STOP") + " " + name + ": " + text)
    if not good and not warn: bad.append(name)
def islands(o):
    """the loose pieces of a mesh: lists of polygons, as [[vertex, ...], ...] in world space"""
    bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); seen, out = set(), []
    for v in bm.verts:
        if v.index in seen: continue
        stack, isl = [v], set(); seen.add(v.index)
        while stack:
            x = stack.pop(); isl.add(x.index)
            for e in x.link_edges:
                y = e.other_vert(x)
                if y.index not in seen: seen.add(y.index); stack.append(y)
        out.append([[tuple(o.matrix_world@o.data.vertices[i].co) for i in p.vertices] for p in o.data.polygons if p.vertices[0] in isl])
    bm.free(); return out
def tree(polys):
    v = [c for p in polys for c in p]; f, i = [], 0
    for p in polys: f.append(list(range(i, i+len(p)))); i += len(p)
    return BVHTree.FromPolygons(v, f)

M = {o.name: o for o in bpy.context.scene.objects if o.type == 'MESH'}; V = {k: np.array([o.matrix_world@v.co for v in o.data.vertices]) for k, o in M.items()}
allv = np.vstack(list(V.values())); lo, hi = allv.min(0), allv.max(0); S = P["size_m"]; size, want = hi-lo, np.array(S[int(ARG[1])-1] if isinstance(S[0], list) else S, float)   # one size, or one per variant
ok("size within 5 %", (np.abs(size-want) <= .05*want).all(), "%.2f x %.2f x %.2f m = %.1f x %.1f x %.1f studs (wanted %.2f x %.2f x %.2f m)" % (*size, *size/ST, *want))
c = allv[allv[:, 2] < lo[2]+.01] if P["pivot"] == "foot" else allv; c = (c.min(0)+c.max(0))/2; org = max(o.matrix_world.translation.length for o in M.values())
ok("pivot "+P["pivot"], abs(lo[2]) < .001 and np.abs(c[:2]).max() < .01 and org < .001, "ground at z %.3f m, pivot point %.3f m from the origin, part origins %.3f m off" % (lo[2], np.abs(c[:2]).max(), org))
need = {p["name"] for p in P["parts"]}; miss, extra = sorted(need-set(M)), sorted(set(M)-need)
ok("parts as listed", not miss and not extra, ", ".join(sorted(M)) + (" | missing %s" % miss if miss else "") + (" | not listed %s" % extra if extra else ""))
for o in M.values(): o.data.calc_loop_triangles()
T = {k: len(o.data.loop_triangles) for k, o in M.items()}; BUDGET = P["lod_triangles"] if ARG[2:3] == ["lod"] else P["triangles"]
ok("triangles"+" (LOD)"*(BUDGET != P["triangles"]), sum(T.values()) <= BUDGET and max(T.values()) <= 20000, "%d of %d (%s)" % (sum(T.values()), BUDGET, ", ".join("%s %d" % kv for kv in T.items())))
big = max(np.ptp(V[k], 0).max()/ST for k in M); ok("<= 2,048 studs a part", big <= 2048, "largest %.1f studs" % big)
ok("one material a part", all(len(o.data.materials) == 1 and o.data.materials[0] for o in M.values()), ", ".join("%s %s" % (k, [m.name for m in o.data.materials if m]) for k, o in M.items()))
ok("UVs on every part", all(o.data.uv_layers for o in M.values()), "%d of %d" % (sum(bool(o.data.uv_layers) for o in M.values()), len(M)))
if P["kind"] != "foliage":
    far = []
    for k, o in M.items():
        isl = islands(o)
        for i, a in enumerate(isl):
            rest = [p for j, b in enumerate(isl) if j != i for p in b]
            if not rest: continue
            t = tree(rest); d = 0 if tree(a).overlap(t) else min(t.find_nearest(v)[3] for p in a for v in p)
            if d > .01: far.append("%s piece %d: %.1f cm" % (k, i+1, d*100))
    ok("no loose piece over 1 cm from its part", not far, "; ".join(far) or "every piece touches its part")
bad_maps, TX = [], os.path.join(ROOT, "Textures")
for m in P["materials"].values():                                      # every material: colour map + normal + roughness (+ metal) of the same size
    c = m.get("texture") or PROP+"_Palette.png"; st = os.path.splitext(c)[0]
    for f in [st+"_"+k+".png" for k in ("Normal", "Rough")+(("Metal",) if "metal" in m else ())]:
        if not os.path.exists(os.path.join(TX, f)): bad_maps.append(f+" missing"); continue
        a, b = bpy.data.images.load(os.path.join(TX, f)), bpy.data.images.load(os.path.join(TX, c))
        if tuple(a.size) != tuple(b.size): bad_maps.append("%s %dx%d, colour map %dx%d" % (f, *a.size, *b.size))
        if f.endswith("_Normal.png"):
            a.colorspace_settings.name = 'Non-Color'; blue = np.array(a.pixels[:]).reshape(-1, 4)[:, 2].mean()
            if open(os.path.join(TX, f), "rb").read(26)[25] != 2 or blue <= .7: bad_maps.append("%s: RGB %s, mean blue %.2f" % (f, open(os.path.join(TX, f), "rb").read(26)[25] == 2, blue))
ok("PBR maps for every material", not bad_maps, "; ".join(bad_maps) or "normal, roughness (and metal) maps match their colour maps")
files = [f for d in ("Textures", "Build") for f in glob.glob(os.path.join(glob.escape(ROOT), d, "*")) if os.path.isfile(f)]
px = {os.path.basename(f): tuple(bpy.data.images.load(f).size) for f in files if f.endswith(".png")}
ok("textures <= 1024 px", all(max(s) <= 1024 for s in px.values()), ", ".join("%s %dx%d" % (k, *s) for k, s in px.items()) or "none")
mb = {os.path.basename(f): os.path.getsize(f)/2**20 for f in files}; ok("files <= 25 MB", all(v <= 25 for v in mb.values()), "largest %.2f MB" % max(mb.values(), default=0))
text = " ".join(open(f, encoding="utf8", errors="replace").read() for f in [os.path.join(ROOT, n) for n in ("prop.json", "build.py", "NOTES.md", "brief.txt")] if os.path.exists(f))
text = (text+" "+" ".join(list(M)+[m.name for m in bpy.data.materials]+[os.path.basename(f) for f in files])).lower()
word = sorted({w for w in BRANDS if re.search(r"(?<![a-z])%s(?![a-z])" % re.escape(w), text)})
try: secret = [i for i, l in enumerate(open(os.path.join(REPO, ".claude", "guard-private.txt"), encoding="utf-8-sig").read().splitlines(), 1) if l.strip() and not l.startswith("#") and l.strip().lower() in text]
except FileNotFoundError: secret = None; ok("private words", False, ".claude/guard-private.txt is missing, not checked", warn=True)
ok("no brand or private words", not word and not secret, "brands: %s; private words on lines: %s" % (word or "none", secret or "none"))   # the private word itself is never printed
print("RESULT", "PASS" if not bad else "FAIL: "+", ".join(bad)); sys.stdout.flush(); sys.exit(1 if bad else 0)

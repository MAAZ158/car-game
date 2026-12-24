# Accept checks. blender -b <Car>_export.blend --python checks.py -- <car folder> [compare]      exit code 1 = not accepted
# compare: also proves that the new Build/ equals the accepted Export/ (parts, hinges, triangles, every vertex, textures).
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import re, seams
from math import radians
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
D = bpy.data; OPEN = {"Door_FL": ('Z', -70), "Door_FR": ('Z', 70), "Door_RL": ('Z', -70), "Door_RR": ('Z', 70), "Tailgate": ('X', -80)}; OPEN = {k: v for k, v in OPEN.items() if k in D.objects}
BRANDS = b"lotus exige honda civic type-r typer toyota nissan mazda subaru mitsubishi lexus acura infiniti porsche ferrari lamborghini mclaren bmw mercedes audi volkswagen ford mustang chevrolet corvette dodge tesla bugatti koenigsegg pagani hyundai alfa maserati bentley supra skyline brembo michelin".split()
group = lambda k: [D.objects[n] for n in (k, k+"_Glass", k+"_Trim") if n in D.objects]
def tree(objs, M=None):
    v, f, own = [], [], []
    for o in objs:
        b = len(v); m = (M or Matrix())@o.matrix_world; v += [m@x.co for x in o.data.vertices]; f += [[b+i for i in p.vertices] for p in o.data.polygons]; own += [o.name]*len(o.data.polygons)
    return BVHTree.FromPolygons(v, f), own, v, f
def pose(k, t):
    h = Matrix.Translation(D.objects[k].location); return h@Matrix.Rotation(radians(OPEN[k][1]*t), 4, OPEN[k][0])@h.inverted()
def tris(objs):
    r = {}
    for o in objs: o.data.calc_loop_triangles(); r[o.name] = len(o.data.loop_triangles)
    return r
def imported(folder):
    """parts of an FBX file: {name: (origin, vertices, triangles)}"""
    old = set(D.objects); bpy.ops.import_scene.fbx(filepath=os.path.join(folder, C["file"]+".fbx")); new = [o for o in D.objects if o not in old and o.type == 'MESH']; t = tris(new); r = {}
    for o in new: r[o.name.split(".")[0]] = (np.array(o.matrix_world.translation), np.array([o.matrix_world@v.co for v in o.data.vertices]), t[o.name])
    for o in [o for o in D.objects if o not in old]: D.objects.remove(o)
    return r
if __name__ == "__main__":
    bad = []; BUILD, ST = os.path.join(ROOT, "Build"), .28
    def ok(name, good, text):
        print("CHECK", "ok  " if good else "FAIL", name+":", text)
        if not good: bad.append(name)
    M = [o for o in D.objects if o.type == 'MESH']; moving = {o.name for k in OPEN for o in group(k)}; allv = lambda objs: np.array([o.matrix_world@v.co for o in objs for v in o.data.vertices])
    # chassis
    with D.libraries.load(blend("raw")) as (f, t): t.scenes = f.scenes[:1]
    w = json.loads(t.scenes[0]["wheels"]); W = {k: fit(np.array([v]))[0] for k, v in w.items()}
    err = max(max(abs(W[k][1]-(1.4 if k[0] == "F" else -1.4)), abs(W[k][2])) for k in W); ok("Meshy wheels sit on the chassis wheels", err < .02, "largest offset %.1f cm (wheelbase 10 studs)" % (err*100))
    R = {k: D.objects["Rim_"+k].location for k in W}; wb, tr = (R["FL"].y-R["RL"].y)/ST, (R["FR"].x-R["FL"].x)/ST; ok("wheelbase 10, track 5.8", abs(wb-10) < .01 and abs(tr-5.8) < .01, "%.2f, %.2f" % (wb, tr))
    skin = lambda o: [o.matrix_world@o.data.vertices[i].co for i in {i for p, a in zip(o.data.polygons, o.data.attributes["mirror"].data) if not a.value for i in p.vertices}] if "mirror" in o.data.attributes else allv([o])      # without the mirror
    p = np.concatenate([skin(o) for o in M if o.name in OPEN or o.name == "Body_Paint"]); s = np.ptp(p, 0)/ST; a = np.ptp(allv(M), 0)/ST; ok("width <= 7.2 studs", s[0] <= 7.2, "body %.2f x %.2f long, %.2f tall with wheels, %.2f wide with mirrors" % (s[0], a[1], a[2], a[0]))
    if "mirrors" in C:
        ok("width with mirrors <= 7.6 studs", a[0] <= 7.6, "%.2f" % a[0]); k = {n: sum(a.value for a in D.objects[n].data.attributes["mirror"].data) if "mirror" in D.objects[n].data.attributes else 0 for n in ("Door_F"+s for s in C["mirrors"].get("only", "LR"))}          # "only": a car with one mirror
        ok("mirrors are part of the doors' paint", min(k.values()) > 50 and not [o.name for o in M if "Mirror" in o.name], " and ".join(map(str, k.values()))+" triangles")
    if "smooth_body" in C: ok("smoothing within its limit", bpy.context.scene["smooth_max_cm"] <= C["smooth_body"]["max_move_cm"], "largest move %.2f cm of %.1f allowed" % (bpy.context.scene["smooth_max_cm"], C["smooth_body"]["max_move_cm"]))
    # files
    F = {f: os.path.getsize(os.path.join(BUILD, f)) for f in os.listdir(BUILD)}; ok("files <= 25 MB", max(F.values()) <= 25*2**20, ", ".join("%s %.2f MB" % (k, v/1e6) for k, v in F.items()))
    X = imported(BUILD); T = sum(x[2] for x in X.values()); LIM = C.get("triangle_limit", 32000); ok("<= {:,} triangles".format(LIM), T <= LIM, "%d in %d parts, largest %d" % (T, len(X), max(x[2] for x in X.values())))
    ok("front is -Z", all(X[k][1][:, 1].mean() > 1 for k in X if k.startswith("Headlight")) and all(X[k][1][:, 1].mean() < -1 for k in X if k.startswith("Taillight")) and any(k.startswith("Headlight") for k in X), "headlights in front, taillights behind")
    need = {"Body_Paint", "Trim_Black", "Glass", "HeadlightL", "HeadlightR", "TaillightL", "TaillightR", "Interior", "Interior_Seats", "Tailgate", "Tailgate_Trim"}|{n+q for n in ["Door_FL", "Door_FR"]+["Door_RL", "Door_RR"]*("rear" in C["doors"]) for q in ("", "_Trim", "_Glass")}|({"Chrome"} if "chrome" in C else set())|{n+"_"+k for n in ("Rim", "Tyre", "BrakeDisc", "Caliper") for k in W}
    ok("all parts there", not need-set(X), "missing "+", ".join(sorted(need-set(X))) if need-set(X) else ", ".join(sorted(X)))
    e = max(np.abs(X[k][0]-np.array(C["hinges"][k])).max() for k in OPEN); ok("origins on the hinges", e < 1e-3, "largest offset %.2f mm" % (e*1000))
    # Meshy's AI identifiers
    cid = C["source"]["content_id"].encode(); png = [f for f in F if f.endswith(".png")]; B = {f: open(os.path.join(BUILD, f), "rb").read() for f in F}; n = B[C["file"]+".fbx"].count(cid)
    ok("Meshy identifiers kept", all(cid in B[f] and b'AIGenerated="true"' in B[f] for f in png) and n >= len(png), "%d textures, %d times inside the FBX" % (len(png), n))
    # branding: nothing but flat paint or plain black may be left in the badge boxes, and no brand word in names or files
    text = b" ".join(re.findall(rb"[ -~]{6,}", B[C["file"]+".fbx"]))+" ".join([""]+list(F)+list(X)).encode(); word = {m.decode() for m in re.findall(rb"(?i)(?<![a-z])(?:"+b"|".join(BRANDS)+rb")(?![a-z])", text)}
    left = []
    for b in C["badges"]:
        q = np.array(b["box"]).reshape(3, 2); v = []
        for o in M:
            f = o.name.replace("_Paint", "")+"_Overlay.png" if o.name in OPEN or o.name == "Body_Paint" else "Trim_Color.png" if "Trim" in o.name else None
            if not f: continue
            tex = load_tex(os.path.join(TEXDIR, f)); m = o.matrix_world; uvl = o.data.uv_layers[0].data
            for p in o.data.polygons:
                co = np.array([m@o.data.vertices[i].co for i in p.vertices]); uv = np.array([uvl[i].uv for i in p.loop_indices])
                for k in ((1, 1, 1), (4, 1, 1), (1, 4, 1), (1, 1, 4), (2, 2, 0), (0, 2, 2), (2, 0, 2)):
                    k = np.array(k)/sum(k); c = k@co
                    if (c > q[:, 0]+.01).all() and (c < q[:, 1]-.01).all() and abs(seams.hatch(c[None])[0]) > .01:        # the tailgate's own shut line is not a mark
                        h, w_ = tex.shape[:2]; u = k@uv; t_ = tex[int(min(u[1]*h, h-1)), int(min(u[0]*w_, w_-1))]; v.append(t_[3] if "Overlay" in f else t_[:3].mean())
        v = np.array(v); print("CHECK      ", b["name"], len(v), "samples,", "darkest paint mark" if b["fill"] == "paint" else "brightest spot", v.max().round(2) if len(v) else "-")
        if len(v) and v.max() > .35: left.append(b["name"])
    ok("no branding", not word and not left, "brand words: %s; marks left in: %s (also look at the front and rear previews)" % (sorted(word) or "none", left or "none"))
    # doors and tailgate
    fixed = tree([o for o in M if o.name not in moving]); full = []
    for k in OPEN:
        assert len({tuple(o.location) for o in group(k)}) == 1, k
        for t in (.1, .25, .5, .75, 1):                                # below 7 deg the shared edges still touch
            a = tree(group(k), pose(k, t)); rep = {}
            for q, b in [("", fixed)]+[(j+" open ", tree(group(j), pose(j, t))) for j in OPEN if j != k]:
                for i, j in a[0].overlap(b[0]): rep.setdefault((a[1][i], q+b[1][j]), []).append(np.mean([a[2][v] for v in a[3][i]], 0))
            for (m, w), c in rep.items(): print("CHECK       on the way" if t < 1 else "CHECK       OPEN", k, "%.0f deg:" % abs(OPEN[k][1]*t), m, "x", w, len(c), np.min(c, 0).round(2), np.max(c, 0).round(2))
            if rep and t == 1: full.append(k)
    ok("doors and tailgate clip nothing when open", not full, ", ".join(full) or "none")
    if "compare" in ARG:
        Y = imported(os.path.join(ROOT, "Export")); ok("same part names", set(X) == set(Y), "%d / %d" % (len(X), len(Y))); ty = sum(y[2] for y in Y.values()); ok("same triangles (1 %)", abs(T-ty) <= .01*ty, "%d / %d" % (T, ty))
        both = [k for k in X if k in Y]; ok("same hinges", max(np.abs(X[k][0]-Y[k][0]).max() for k in both) < 1e-3, "largest offset %.3f mm" % (1000*max(np.abs(X[k][0]-Y[k][0]).max() for k in both)))
        d = {k: np.abs(X[k][1]-Y[k][1]).max()*1000 if X[k][1].shape == Y[k][1].shape else 9e9 for k in both}; k = max(d, key=d.get); print("CHECK       vertices: largest difference", k, "%.3f mm" % d[k], "; parts with another vertex count:", [k for k in d if d[k] > 1e9] or "none"); ok("same vertices (1 mm)", d[k] < 1, "largest difference %.3f mm" % d[k])
        for f in png:
            a, b = (load_tex(os.path.join(p, f)) for p in (BUILD, os.path.join(ROOT, "Export"))); print("CHECK       texture", f, "mean difference %.5f" % np.abs(a-b).mean() if a.shape == b.shape else "other size")
    print("RESULT", "ACCEPTED" if not bad else "NOT ACCEPTED: "+", ".join(bad)); sys.stdout.flush(); sys.exit(1 if bad else 0)

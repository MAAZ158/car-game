# Builds library.blend: the parts every car shares (wheels, rims, interior, lamps), made by the scripted car's own scripts.
# blender -b --factory-startup --python library.py      (process_car.py runs this when library.blend is missing)
import bpy, bmesh, math, os, subprocess, tempfile
from mathutils import Vector
PIPE = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(os.path.dirname(PIPE), "Civic_Type_R", "Blender", "scripts"); B = [bpy.app.binary_path, "-b", "--python-exit-code", "1"]
def classic_5spoke():
    """five wide solid spokes, a deep polished-style lip and a plain centre cap; wheel space like the other rims: axle = X, outside = +X"""
    bm = bmesh.new(); at = lambda r, a, x: bm.verts.new((x, r*math.cos(a), r*math.sin(a)))
    def revolve(prof, n):
        R = [[at(r, 2*math.pi*i/n, x) for i in range(n)] for r, x in prof]
        for a, b in zip(R, R[1:]):
            for i in range(n): j = (i+1) % n; bm.faces.new((a[i], a[j], b[j], b[i]))
        return R
    revolve([(.205, .055), (.212, .118), (.232, .142), (.250, .150), (.247, .105), (.243, -.150), (.228, -.150)], 36)
    bm.faces.new(revolve([(.072, .060), (.068, .098), (.040, .104), (.036, .122), (.026, .128)], 20)[-1])
    for k in range(5):
        a0 = math.radians(90+72*k); S = []
        for r, w, x, d in ((.060, .027, .092, .040), (.110, .022, .094, .034), (.165, .027, .084, .030), (.214, .038, .070, .026)):       # radius, half width, front face, depth
            S.append([at(math.hypot(r, t), a0+math.atan2(t, r), y) for t, y in ((-w, x-d), (-w, x-.010), (-w*.55, x), (w*.55, x), (w, x-.010), (w, x-d))])
        for a, b in zip(S, S[1:]):
            for i in range(6): j = (i+1) % 6; bm.faces.new((a[i], a[j], b[j], b[i]))
        bm.faces.new(S[0]); bm.faces.new(S[-1][::-1])
    return bm
def split_5spoke():
    """five double spokes, each two slim bars with a slot between them that closes at the rim, and a plain hub; wheel space as above"""
    bm = bmesh.new(); at = lambda r, a, x: bm.verts.new((x, r*math.cos(a), r*math.sin(a)))
    def revolve(prof, n):
        R = [[at(r, 2*math.pi*i/n, x) for i in range(n)] for r, x in prof]
        for a, b in zip(R, R[1:]):
            for i in range(n): j = (i+1) % n; bm.faces.new((a[i], a[j], b[j], b[i]))
        return R
    revolve([(.216, .060), (.222, .124), (.240, .146), (.250, .148), (.243, -.150), (.228, -.150)], 32)
    bm.faces.new(revolve([(.058, .050), (.054, .094), (.032, .102), (.028, .096)], 14)[-1])
    def bar(a0, rows):
        S = [[at(math.hypot(r, t), a0+math.atan2(t, r), y) for t, y in ((m-w, x-.040), (m-w, x-.004), (m-w*.6, x), (m+w*.6, x), (m+w, x-.004), (m+w, x-.040))] for r, m, w, x in rows]      # radius, middle, half width, front face
        for a, b in zip(S, S[1:]):
            for i in range(5): bm.faces.new((a[i], a[i+1], b[i+1], b[i]))
    for k in range(5):
        a0 = math.radians(90+72*k)
        for s in (-1, 1): bar(a0, [(.046, s*.0165, .0095, .098), (.150, s*.0225, .0100, .103), (.236, s*.0280, .0130, .122)])
        bar(a0, [(.190, 0, .0200, .104), (.234, 0, .0200, .119)])      # closes the slot
    return bm
def ten_spoke():
    """ten slim straight spokes, evenly spaced, wider at the hub, a thin lip and a plain cap; wheel space as above"""
    bm = bmesh.new(); at = lambda r, a, x: bm.verts.new((x, r*math.cos(a), r*math.sin(a)))
    def revolve(prof, n):
        R = [[at(r, 2*math.pi*i/n, x) for i in range(n)] for r, x in prof]
        for a, b in zip(R, R[1:]):
            for i in range(n): j = (i+1) % n; bm.faces.new((a[i], a[j], b[j], b[i]))
        return R
    revolve([(.222, .070), (.228, .130), (.241, .147), (.250, .148), (.243, -.150), (.228, -.150)], 30)
    bm.faces.new(revolve([(.066, .050), (.060, .088), (.034, .098), (.028, .094)], 10)[-1])
    for k in range(10):
        a0 = math.radians(90+36*k)
        S = [[at(math.hypot(r, t), a0+math.atan2(t, r), y) for t, y in ((-w, x-.036), (-w*.75, x), (w*.75, x), (w, x-.036))] for r, w, x in ((.050, .0150, .092), (.130, .0100, .102), (.235, .0105, .128))]      # radius, half width, front face
        for a, b in zip(S, S[1:]):
            for i in range(3): bm.faces.new((a[i], a[i+1], b[i+1], b[i]))
    return bm
def y_spoke():
    """ten slim spokes that each split into two halfway, so twenty reach the rim evenly, a thin lip and a plain cap; wheel space as above"""
    bm = bmesh.new(); at = lambda p, x: bm.verts.new((x, p[0], p[1]))
    def revolve(prof, n):
        R = [[at((r*math.cos(2*math.pi*i/n), r*math.sin(2*math.pi*i/n)), x) for i in range(n)] for r, x in prof]
        for a, b in zip(R, R[1:]):
            for i in range(n): j = (i+1) % n; bm.faces.new((a[i], a[j], b[j], b[i]))
        return R
    revolve([(.222, .070), (.228, .130), (.241, .147), (.250, .148), (.243, -.150), (.228, -.150)], 30)
    bm.faces.new(revolve([(.052, .060), (.048, .094), (.030, .102), (.026, .098)], 10)[-1])
    P = lambda r, deg: (r*math.cos(math.radians(deg)), r*math.sin(math.radians(deg)))
    def bar(p, q, w0, w1, x0, x1):
        d = math.hypot(q[0]-p[0], q[1]-p[1]); n = ((p[1]-q[1])/d, (q[0]-p[0])/d)
        S = [[at((c[0]+n[0]*t, c[1]+n[1]*t), y) for t, y in ((-w, x-.016), (-w*.7, x), (w*.7, x), (w, x-.016))] for c, w, x in ((p, w0, x0), (q, w1, x1))]
        for i in range(3): bm.faces.new((S[0][i], S[0][i+1], S[1][i+1], S[1][i]))
    for k in range(10):
        a = 90+36*k; bar(P(.040, a), P(.130, a), .0070, .0080, .092, .104)
        for s in (-1, 1): bar(P(.122, a+s*.8), P(.236, a+s*9), .0052, .0050, .103, .130)
    return bm
STYLES = {"classic_5spoke": classic_5spoke, "split_5spoke": split_5spoke, "ten_spoke": ten_spoke, "y_spoke": y_spoke}                            # car.json "rim_style"; without it a car gets the scripted car's rims
KEEP = ("Tyre_", "Rim_", "BrakeDisc_", "Caliper_", "Interior", "Headlight", "Taillight", "Reverse", "Light_")
with tempfile.TemporaryDirectory() as t:                               # in a temp folder: the scripted car's own .blend files stay as they are
    d = os.path.join(t, "Civic_Type_R_detail.blend")
    subprocess.run(B+["--python", os.path.join(S, "detail.py"), "--python-expr", "import bpy; bpy.ops.wm.save_as_mainfile(filepath=%r)" % d], check=True, stdout=subprocess.DEVNULL)
    subprocess.run(B+[d, "--python", os.path.join(S, "export_prep.py")], check=True, stdout=subprocess.DEVNULL)
    bpy.ops.wm.open_mainfile(filepath=os.path.join(t, "Civic_Type_R_export.blend"))
    for o in [o for o in bpy.data.objects if not o.name.startswith(KEEP)]: bpy.data.objects.remove(o)
    n = {o.name: len(o.data.polygons) for o in bpy.data.objects}; assert sum(k.startswith(KEEP[:4]) for k in n) == 16 and "Interior" in n, n
    for s, f in STYLES.items():
        for w in ("FL", "FR", "RL", "RR"):
            bm = f(); old = bpy.data.objects["Rim_"+w]
            if w[1] == "L":
                for v in bm.verts: v.co.x = -v.co.x
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new("Rim"); bm.to_mesh(me); bm.free(); me.materials.append(old.data.materials[0]); me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(35))
            o = bpy.data.objects.new("RimStyle_%s_%s" % (s, w), me); bpy.context.scene.collection.objects.link(o); o.location = old.location
    bpy.data.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(PIPE, "library.blend")); print("LIBRARY", n)

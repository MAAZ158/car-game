# Helpers for every <Prop>/build.py (README "Rules for build.py"). process_prop.py runs, for each variant:
#   blender -b --factory-startup --python <Prop>/build.py --python lib.py -- <prop folder> <variant>
# build.py makes the parts with these helpers; lib.py, run after it as a script, sets the pivot and saves Blender/<Prop>[_V<n>].blend.
# Metres, Z up, ground at z = 0. Every helper returns a mesh object with a UV layer; part() turns pieces into one finished part.
import bpy, numpy as np, os, sys, json, random, zlib, struct
from math import cos, sin, pi, radians
from mathutils import Vector, Matrix

ARG = sys.argv[sys.argv.index("--")+1:]; ROOT = os.path.abspath(ARG[0]); PROP = os.path.basename(ROOT)
P = json.load(open(os.path.join(ROOT, "prop.json"), encoding="utf8")); VARIANT = int(ARG[1]) if len(ARG) > 1 else 1
LOD = ARG[2:3] == ["lod"]                                              # the LOD run (lod_triangles set): build.py makes its cheap version
SIZE = P["size_m"][VARIANT-1] if isinstance(P["size_m"][0], list) else P["size_m"]      # size_m: one [x, y, z], or one per variant
TEX = os.path.join(ROOT, "Textures"); os.makedirs(TEX, exist_ok=True)
PALETTE = PROP+"_Palette.png"; CELLS = {}

def seeded(name):
    """a random generator that gives the same numbers on every build of this variant (name: what it is for, e.g. "branches")"""
    return random.Random(zlib.crc32(("%s/%d" % (name, VARIANT)).encode()))

def mesh(name, verts, faces):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); me.uv_layers.new(name="UVMap"); me.validate()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o

def write_png(path, px):
    """px: (height, width, channels) floats 0..1, bottom row first; 1 = grey, 3 = RGB, 4 = RGBA; 8 bit, written as given (no colour management)"""
    px = (np.clip(px, 0, 1)*255+.5).astype(np.uint8)[::-1]; h, w, c = px.shape
    chunk = lambda t, d: struct.pack(">I", len(d))+t+d+struct.pack(">I", zlib.crc32(t+d))
    open(path, "wb").write(b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, {1: 0, 3: 2, 4: 6}[c], 0, 0, 0))
                           +chunk(b"IDAT", zlib.compress(b"".join(b"\0"+r.tobytes() for r in px), 9))+chunk(b"IEND", b""))

def maps(name, colour, height=None, d=None, rough=None, metal=None):
    """writes Textures/<name> and its PBR maps: <name>_Normal.png (tangent space, OpenGL: green = +v), <name>_Rough.png, and <name>_Metal.png when
    the material sets "metal". From height (0..1, bottom row first) and the material d: "normal" = typical tilt (0.3 soft .. 1 strong),
    "rough" = a value or [lo, hi] (high parts get lo). No height: a flat normal map and even roughness. rough, metal: ready maps (the palette)."""
    d = d or {}; base = os.path.join(TEX, os.path.splitext(name)[0]); write_png(os.path.join(TEX, name), colour); h0, w0 = colour.shape[:2]
    lo, hi = (d.get("rough", .5),)*2 if not isinstance(d.get("rough"), list) else d["rough"]
    if height is None: n = np.zeros((h0, w0, 3)); n[..., 2] = 1; rough = np.full((h0, w0), (lo+hi)/2) if rough is None else rough
    else:
        gx, gy = (np.roll(height, -1, 1)-np.roll(height, 1, 1))/2, (np.roll(height, -1, 0)-np.roll(height, 1, 0))/2       # wraps: textures tile
        k = d.get("normal", .5)/max(np.percentile(np.hypot(gx, gy), 95), 1e-6); n = np.dstack([-k*gx, -k*gy, np.ones_like(gx)])
        rough = hi-(hi-lo)*height if rough is None else rough
    write_png(base+"_Normal.png", n/np.linalg.norm(n, axis=2, keepdims=True)*.5+.5); write_png(base+"_Rough.png", rough[..., None])
    if metal is None and "metal" in d: metal = np.full((h0, w0), d["metal"])
    if metal is not None: write_png(base+"_Metal.png", metal[..., None])

def texture(name, size, fn):
    """writes Textures/<name> (+ PBR maps, see maps) from fn(u, v) -> (size, size, 4) RGBA or (size, size, 5) RGBA + height, floats 0..1;
    u, v run 0..1 (v up). The material whose "texture" is <name> sets the map strengths. Foliage and bark textures are made this way."""
    u, v = np.meshgrid((np.arange(size)+.5)/size, (np.arange(size)+.5)/size); px = fn(u, v)
    maps(name, px[..., :4], px[..., 4] if px.shape[2] > 4 else None, next((d for d in P["materials"].values() if d.get("texture") == name), {}))

def palette():
    """Textures/<Prop>_Palette.png (+ maps): one 8 px cell per untextured material of prop.json, in its colour, roughness and metal; returns {material: cell centre uv}"""
    if not CELLS:
        names = [k for k, d in P["materials"].items() if not d.get("texture")]; px = np.ones((8, 8*len(names), 4)); r, m = np.zeros((8, 8*len(names))), np.zeros((8, 8*len(names)))
        for i, k in enumerate(names):
            d = P["materials"][k]; px[:, 8*i:8*i+8, :3] = d["colour"]; r[:, 8*i:8*i+8] = np.mean(d.get("rough", .5)); m[:, 8*i:8*i+8] = d.get("metal", 0); CELLS[k] = ((i+.5)/len(names), .5)
        maps(PALETTE, px, rough=r, metal=m if any("metal" in P["materials"][k] for k in names) else None)
    return CELLS

def material(k):
    """the Blender material of prop.json material k: its texture (or the palette) with its normal, roughness and metal maps"""
    if k in bpy.data.materials: return bpy.data.materials[k]
    d = P["materials"][k]; m = bpy.data.materials.new(k)
    if not d.get("texture"): palette()                                 # writes the PNGs before they are loaded below
    m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); name = d.get("texture") or PALETTE
    def img(f, data):
        x = nt.nodes.new("ShaderNodeTexImage"); x.image = bpy.data.images.load(os.path.join(TEX, f), check_existing=True); x.interpolation = 'Linear' if d.get("texture") else 'Closest'
        if data: x.image.colorspace_settings.name = 'Non-Color'
        return x
    x = img(name, False); nt.links.new(x.outputs[0], b.inputs["Base Color"]); base = os.path.splitext(name)[0]
    nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(img(base+"_Normal.png", True).outputs[0], nm.inputs["Color"]); nt.links.new(nm.outputs[0], b.inputs["Normal"])
    nt.links.new(img(base+"_Rough.png", True).outputs[0], b.inputs["Roughness"])
    if os.path.exists(os.path.join(TEX, base+"_Metal.png")): nt.links.new(img(base+"_Metal.png", True).outputs[0], b.inputs["Metallic"])
    if d.get("alpha"): nt.links.new(x.outputs[1], b.inputs["Alpha"]); m.surface_render_method = 'DITHERED'
    return m

def part(name, objects):
    """joins pieces of one material into the part `name` of prop.json: transforms applied, one material, UVs into its palette cell, smooth below 40 deg"""
    spec = next(p for p in P["parts"] if p["name"] == name); k = spec["material"]
    for o in objects: o.data.transform(o.matrix_basis); o.matrix_basis = Matrix()       # basis: matrix_world is stale until the scene updates
    o = objects[0]
    if len(objects) > 1:
        with bpy.context.temp_override(active_object=o, selected_editable_objects=objects): bpy.ops.object.join()
    o.name = o.data.name = name; o.data.materials.clear(); o.data.materials.append(material(k))
    if not P["materials"][k].get("texture"): uv = o.data.uv_layers[0].data; uv.foreach_set("uv", np.tile(CELLS[k], len(uv)))
    for f in o.data.polygons: f.use_smooth = True
    o.data.set_sharp_from_angle(angle=radians(40)); return o

def tube_along(points, r, sides, name="tube"):
    """open tube through the points (no end caps: its ends go inside other pieces); r: one radius, or one per point (taper).
    UVs: u once around, v along the length in circumferences (square texels on a tiling bark texture)"""
    p = [Vector(q) for q in points]; R = list(r) if isinstance(r, (list, tuple)) else [r]*len(p)
    t = [(p[min(i+1, len(p)-1)]-p[max(i-1, 0)]).normalized() for i in range(len(p))]; n = t[0].orthogonal().normalized(); verts = []
    for i in range(len(p)):
        n = (n-t[i]*n.dot(t[i])).normalized(); b = t[i].cross(n)          # frame carried along the path, so the tube does not twist
        verts += [p[i]+R[i]*(cos(a)*n+sin(a)*b) for a in (2*pi*j/sides for j in range(sides))]
    o = mesh(name, verts, [(i*sides+j, i*sides+(j+1) % sides, (i+1)*sides+(j+1) % sides, (i+1)*sides+j) for i in range(len(p)-1) for j in range(sides)])
    L = [0]
    for i in range(1, len(p)): L.append(L[-1]+(p[i]-p[i-1]).length/(pi*(R[i]+R[i-1])))
    o.data.uv_layers[0].data.foreach_set("uv", [c for i in range(len(p)-1) for j in range(sides) for c in (j/sides, L[i], (j+1)/sides, L[i], (j+1)/sides, L[i+1], j/sides, L[i+1])])
    return o

def lathe(profile, sides, name="lathe"):
    """surface of revolution around Z. profile [(r, z), ...] listed from the bottom up (normals then point out); r = 0 closes that end"""
    verts, rings = [], []
    for r, z in profile:
        rings.append(list(range(len(verts), len(verts)+(1 if r == 0 else sides))))
        verts += [(0, 0, z)] if r == 0 else [(r*cos(2*pi*j/sides), r*sin(2*pi*j/sides), z) for j in range(sides)]
    faces = [tuple(dict.fromkeys((a[j % len(a)], a[(j+1) % len(a)], b[(j+1) % len(b)], b[j % len(b)]))) for a, b in zip(rings, rings[1:]) for j in range(sides)]   # at r = 0 a quad becomes a triangle
    return mesh(name, verts, faces)

def card(w, h, name="card"):
    """upright w x h quad facing -Y, bottom edge centred on the origin, UVs 0..1. Foliage: crossed cards with an alpha texture material."""
    o = mesh(name, [(-w/2, 0, 0), (w/2, 0, 0), (w/2, 0, h), (-w/2, 0, h)], [(0, 1, 2, 3)]); o.data.uv_layers[0].data.foreach_set("uv", (0, 0, 1, 0, 1, 1, 0, 1)); return o

def bevel(o, w, segments=2):
    """rounds the edges sharper than 30 deg by w metres"""
    m = o.modifiers.new("bevel", 'BEVEL'); m.width = w; m.segments = segments; m.limit_method = 'ANGLE'; m.angle_limit = radians(30)
    with bpy.context.temp_override(object=o, active_object=o): bpy.ops.object.modifier_apply(modifier=m.name)
    return o

def set_pivot(kind):
    """moves the parts so the origin is the pivot: foot = centre of the lowest points (pole foot, trunk base), base_centre = centre of the footprint; ground z = 0"""
    bpy.context.view_layer.update(); objs = [o for o in bpy.context.scene.objects if o.type == 'MESH']; v = np.array([o.matrix_world@x.co for o in objs for x in o.data.vertices])
    low = v[v[:, 2] < v[:, 2].min()+.01] if kind == "foot" else v; d = Vector((*(-(low.min(0)[:2]+low.max(0)[:2])/2), -v[:, 2].min()))
    for o in objs: o.data.transform(Matrix.Translation(d)@o.matrix_world); o.matrix_world = Matrix()

if __name__ == "__main__":                                             # run after build.py: finish and save
    set_pivot(P["pivot"]); f = os.path.join(ROOT, "Blender", PROP+("_V%d" % VARIANT if P.get("variants", 1) > 1 else "")+"_LOD"*LOD+".blend")
    os.makedirs(os.path.dirname(f), exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=f); print("BUILT", os.path.basename(f))
else:                                                                  # imported by build.py: start from an empty scene
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)

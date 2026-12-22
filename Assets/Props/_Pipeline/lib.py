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
    x = img(name, False); base = os.path.splitext(name)[0]
    if d.get("tint"):                                                  # "tint": the colour map times this, as SurfaceAppearance.Color does in Roblox
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; mx.inputs[7].default_value = (*d["tint"], 1)
        nt.links.new(x.outputs[0], mx.inputs[6]); nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    else: nt.links.new(x.outputs[0], b.inputs["Base Color"])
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

# ---- Kirigaoka shared sheet: one 1024 px texture for all Kirigaoka buildings (byte-identical for each of them: fixed seeds, no prop.json input).
# Strips (full width, top to bottom) repeat sideways: (name, height px, metres across the full width). Below them a row of 96 px cells.
STRIPS = [("roof", 160, 4.0), ("tile_ends", 32, 4.0), ("dark_planks", 64, 4.0), ("light_planks", 64, 4.0), ("cream_plaster", 64, 4.0), ("white_plaster", 64, 4.0),
          ("concrete", 64, 4.0), ("lattice", 80, 3.0), ("sliding_doors", 96, 3.6), ("shutter", 64, 3.0), ("metal", 32, 2.0), ("railing", 48, 3.0),
          ("storehouse", 48, 3.0), ("asphalt", 48, 8.0)]
CELLW = [("sign", 288), ("banner", 32), ("standing_sign", 32), ("goods", 96), ("cloth", 64), ("curtain", 64), ("vending", 64), ("leaves", 96), ("flats", 288)]
FLATS = [("black", (.03, .03, .03)), ("interior", (.06, .05, .05)), ("dark_wood", None), ("wood", None), ("cream", None), ("white", (.9, .9, .88)), ("warm_glow", (1, .8, .5)),
         ("paper", (.95, .9, .78)), ("red", (.62, .1, .1)), ("navy", (.1, .13, .25)), ("green", (.2, .38, .18)), ("terracotta", (.55, .3, .2)), ("grey", (.5, .5, .5)),
         ("dark_grey", (.2, .2, .21)), ("metal", (.6, .62, .64)), ("brass", (.7, .55, .25)), ("blue", (.2, .35, .6)), ("yellow", (.85, .7, .2)), ("orange", (.85, .45, .15)),
         ("pink", (.9, .6, .7)), ("sky", (.55, .7, .85)), ("brown", (.35, .22, .13)), ("beige", (.75, .65, .5)), ("light_grey", (.78, .78, .76)), ("glass", (.3, .38, .42)),
         ("rust", (.45, .22, .12)), ("moss", (.35, .4, .2))]                       # 9 x 3 swatches of 32 px in the "flats" cell
TONES = {"": {"roof": (.22, .25, .3), "dark_wood": (.17, .11, .07), "wood": (.55, .4, .26), "cream": (.82, .74, .6), "white": (.9, .88, .83)},
         "_B": {"roof": (.2, .18, .17), "dark_wood": (.26, .14, .08), "wood": (.66, .46, .28), "cream": (.84, .7, .5), "white": (.92, .87, .78)},
         "_C": {"roof": (.24, .29, .27), "dark_wood": (.24, .22, .2), "wood": (.5, .46, .4), "cream": (.76, .75, .7), "white": (.86, .87, .86)}}
REGIONS = {}; _top = 0                                                 # name -> (u0, v0, u1, v1, metres across or None for a cell)
for _n, _h, _m in STRIPS: REGIONS[_n] = (0, 1-(_top+_h)/1024, 1, 1-_top/1024, _m); _top += _h
_x = 0
for _n, _w in CELLW: REGIONS[_n] = (_x/1024, 0, (_x+_w)/1024, 96/1024, None); _x += _w
for _i, (_n, _c) in enumerate(FLATS):
    _u0 = REGIONS["flats"][0]+(_i % 9)*32/1024; _v0 = (2-_i//9)*32/1024; REGIONS["flat_"+_n] = (_u0, _v0, _u0+32/1024, _v0+32/1024, None)

def sheet_uv(region, a, b):
    """uv on the Kirigaoka sheet. Strip: a = metres sideways (it repeats), b = 0..1 up the strip. Cell or "flat_<colour>": a, b = 0..1 across it."""
    u0, v0, u1, v1, m = REGIONS[region]; e = .75/1024                  # stay off the neighbouring region
    return (a/m if m else u0+e+a*(u1-u0-2*e), v0+e+b*(v1-v0-2*e))

def _picture(k, gx, gy):
    """simple pictures for signs (no lettering): 0 hill, 1 waves, 2 sun, 3 leaf, in a unit box gx, gy in -1..1; returns a 0..1 mask"""
    if k == 0: m = (gy < .75*(1-(gx/.9)**2)-.45)&(gy > -.6)&(np.abs(gx) < .9)
    elif k == 1: m = (sum((np.abs(gy-o-.15*np.sin(4*gx)) < .1).astype(int) for o in (.35, 0, -.35)) > 0)&(np.abs(gx) < .85)
    elif k == 2: r = np.hypot(gx, gy); m = (r < .38)|((r > .55)&(r < .8)&(np.cos(8*np.arctan2(gy, gx)) > .5))
    else: u, v = (gx+gy)*.7071, (gy-gx)*.7071; m = ((u/.8)**2+(v/.38)**2 < 1)&~((np.abs(v) < .045)&(np.abs(u) < .65))
    return m.astype(float)

def _sheet(T):
    """colour (1024, 1024, 3), height and roughness of the sheet in tone T (only the colours depend on T)"""
    N = 1024; rgb, hgt, rgh = np.zeros((N, N, 3)), np.zeros((N, N)), np.zeros((N, N)); u = (np.arange(N)+.5)/N
    def noise(seed, h, w, ku=(4, 64), kv=(1, 12), n=10):                # smooth noise 0..1, periodic sideways
        g = np.random.RandomState(seed); uu, vv = np.meshgrid((np.arange(w)+.5)/w, (np.arange(h)+.5)/h); s = np.zeros((h, w))
        for _ in range(n): s += np.sin(2*pi*(g.randint(*ku)*uu+g.randint(*kv)*vv)+g.uniform(0, 2*pi))/g.uniform(1, 3)
        return (s-s.min())/(np.ptp(s)+1e-9)
    def blobs(seed, h, w, gh, gw):                                     # soft patches 0..1: smooth value noise, two octaves, periodic sideways
        out = 0
        for k, a in ((1, .65), (2, .35)):
            r = np.random.RandomState(seed+k).rand(gh*k+1, gw*k); fy = (np.arange(h)+.5)/h*gh*k; fx = (np.arange(w)+.5)/w*gw*k
            iy, ix = fy.astype(int), fx.astype(int); ty, tx = fy-iy, fx-ix; ty, tx = (ty*ty*(3-2*ty))[:, None], (tx*tx*(3-2*tx))[None, :]; j = (ix+1) % (gw*k)
            out = out+a*((r[iy][:, ix]*(1-tx)+r[iy][:, j]*tx)*(1-ty)+(r[iy+1][:, ix]*(1-tx)+r[iy+1][:, j]*tx)*ty)
        return out
    grain_v = lambda U: .5+.5*np.sin(2*pi*U*N/5)*(.6+.4*np.sin(2*pi*U*N/13))          # straight grain, as on the planks: along a vertical member
    grain_h = lambda Y, hp: .5+.5*np.sin(2*pi*Y*hp/5)*(.6+.4*np.sin(2*pi*Y*hp/13))     # and along a horizontal one
    def put(name, c, h, lo, hi):                                       # c: (h, w, 3), h: (h, w) for the region of `name`
        u0, v0, u1, v1, _ = REGIONS[name]; r0, r1, c0, c1 = round(v0*N), round(v1*N), round(u0*N), round(u1*N)
        rgb[r0:r1, c0:c1] = c; hgt[r0:r1, c0:c1] = h; rgh[r0:r1, c0:c1] = hi-(hi-lo)*h
    for k, (name, hp, m) in enumerate(STRIPS):
        U, Y = np.meshgrid(u, (np.arange(hp)+.5)/hp); g = np.random.RandomState(100+k); nz = noise(200+k, hp, N)
        if name == "roof":                                            # pan tiles: 14 columns across (a light round roll, a dark valley), 11 rows up the slope
            cu = (U*14) % 1; d = np.minimum(cu, 1-cu); roll = np.sqrt(np.clip(1-(d/.18)**2, 0, 1)); val = np.sin(pi*np.clip((d-.18)/.32, 0, 1))
            rr = (Y*11) % 1; tint = g.uniform(.88, 1.08, (11, 14))[(Y*11).astype(int), (U*14).astype(int) % 14]; under = rr > .88   # dark line under each row
            h = np.clip(.3+.4*roll-.2*val+.25*(1-rr), 0, 1); c = np.array(T["roof"])*((.6+.65*roll-.3*val)*tint*np.where(under, .35, 1))[..., None]; put(name, c, h, .45, .7)
        elif name == "tile_ends":                                     # round tile ends along the eave, one per channel
            dx, dy = ((U*14) % 1-.5)*N/14, (Y-.5)*hp; r = np.hypot(dx, dy); h = np.clip(1-r/14, 0, 1)**.5*(r < 14)+.3*(np.abs(r-10) < 1.5)
            c = np.array(T["roof"])*(.6+.4*np.clip(h, 0, 1))[..., None]; put(name, c, np.clip(h, 0, 1), .45, .7)
        elif name in ("dark_planks", "light_planks"):                 # vertical boards 0.2 m wide with grooves and grain
            bu = (U*20) % 1; bi = (U*20).astype(int) % 20; gap = (bu < .035)|(bu > .965); bl = blobs(400+k, hp, N, 4, 60)   # straight vertical grain, per-plank brightness
            grain = .5+.5*np.sin(2*pi*bu*g.uniform(5, 9, 20)[bi]+g.uniform(0, 2*pi, 20)[bi])*(.6+.4*np.sin(2*pi*U*N/3)); tone = g.uniform(.72, 1.22, 20)[bi]
            dirt = np.clip(1-Y/.2, 0, 1)*(.7+.3*bl)                        # darker, dirtier wood in the bottom fifth
            h = np.where(gap, 0, .75+.15*grain+.1*bl)
            c = np.array(T["dark_wood" if name[0] == "d" else "wood"])*((.82+.18*grain)*tone*np.where(gap, .3, 1)*(1-.5*dirt))[..., None]; put(name, c, h, .55, .9)
        elif name in ("cream_plaster", "white_plaster", "concrete"):
            base = T["cream"] if name[0] == "c" and name[1] == "r" else T["white"] if name[0] == "w" else (.55, .55, .53)
            bl = blobs(500+k, hp, N, 3, 40); sp = (g.rand(hp, N) > .985)*(name == "concrete"); joint = ((U*4) % 1 < .003)*(name != "concrete")   # faint panel joints every metre
            rain = np.zeros((hp, N))
            for _ in range(16):                                        # thin rain stains running down from the top
                x, L = g.randint(N), g.uniform(.2, .7); rain[:, x:x+2] = np.maximum(rain[:, x:x+2], np.clip((Y[:, :1]-(1-L))/L, 0, 1))
            dirt = np.clip(1-Y/.15, 0, 1)*(.6+.4*bl)                       # dirt at the foot
            h = np.clip(.2+.3*bl+.2*sp-.2*joint, 0, 1); c = np.array(base)*((.92+.08*bl)*(1-.25*sp)*(1-.08*joint)*(1-.12*rain)*(1-.3*dirt))[..., None]; put(name, c, h, .75, .95)
        elif name == "lattice":                                       # dark bars every 0.1 m and a rail, dark room behind
            vb, rail = (U*30) % 1 < .3, np.abs(Y-.5) < .05; bar = vb|rail; wd = np.where(rail&~vb, grain_h(Y, hp), grain_v(U))   # grain along each member
            h = bar*(.8+.2*wd); c = np.where(bar[..., None], np.array(T["dark_wood"])*(.82+.3*wd)[..., None], .05); put(name, c, h, .5, .9)
        elif name == "sliding_doors":                                 # 4 doors: light wood frame, muntins, dark glass
            du = (U*4) % 1; fr = (du < .06)|(du > .94)|(Y < .08)|(Y > .94)|(np.abs(Y-.42) < .025)|(np.abs(Y-.7) < .025)|(np.abs(du-.5) < .02)
            vert = (du < .06)|(du > .94)|(np.abs(du-.5) < .02); wd = np.where(vert, grain_v(U), grain_h(Y, hp))   # grain along each member
            c = np.where(fr[..., None], np.array(T["wood"])*(.82+.25*wd)[..., None], np.array((.22, .27, .31))*(.8+.4*Y)[..., None]); put(name, c, fr*(.85+.15*wd), .1, .7)
        elif name == "shutter":                                       # horizontal slats
            s = np.sin(pi*((Y*30) % 1)); c = np.array((.6, .62, .63))*(.75+.25*s)[..., None]; put(name, c, s, .4, .6)
        elif name == "metal":
            s = noise(300, hp, N, ku=(100, 400), kv=(0, 1)); c = np.array((.5, .52, .55))*(.9+.1*s)[..., None]; put(name, c, .1*s, .35, .45)
        elif name == "railing":                                       # balusters every 0.12 m, top and bottom rail
            bar = ((U*25) % 1 < .18)|(Y > .85)|(Y < .1); c = np.where(bar[..., None], .15, .38)*np.ones(3); put(name, c, bar*1.0, .4, .7)
        elif name == "storehouse":                                    # diagonal tiles with raised white joints
            P = N/21; a, b = (U*N+Y*hp)/P, (U*N-Y*hp)/P; j = (a % 1 < .1)|(b % 1 < .1)
            c = np.where(j[..., None], .9, np.array((.25, .26, .28))*(.85+.3*nz)[..., None]); put(name, c, np.where(j, 1, .35), .6, .85)
        else:                                                         # asphalt with a white line along the middle
            ln = np.abs(Y-.5) < .08; sp = g.rand(hp, N); c = np.where(ln[..., None], .88, (.18+.06*sp)[..., None]*np.ones(3)); put(name, c, .3*ln+.1*sp, .8, .95)
    def cell(name):
        u0, v0, u1, v1, _ = REGIONS[name]; w, h = round((u1-u0)*N), round((v1-v0)*N); return np.meshgrid((np.arange(w)+.5)/w, (np.arange(h)+.5)/h)
    g = np.random.RandomState(7)
    X, Y = cell("sign"); fr = (X < .03)|(X > .97)|(Y < .09)|(Y > .91); gl = sum(_picture(k, (X*4-k-.5)*2.2*.75/.85, (Y-.5)*2.6/.85)*(np.abs(X*4-k-.5) < .45) for k in range(4))   # 15 % smaller: clear of the frame
    put("sign", np.where(fr[..., None], np.array(T["dark_wood"]), np.where(gl[..., None] > 0, .08, np.array((.9, .84, .7)))), fr*1.+.4*(gl > 0), .5, .8)
    for name, bg, ink, ks in (("banner", (.65, .1, .1), .92, (2, 1, 3)), ("standing_sign", (.92, .92, .9), .08, (3, 0, 2))):
        X, Y = cell(name); gl = sum(_picture(ks[k], (X-.5)*2.3, (Y*3-k-.5)*2.3)*(np.abs(Y*3-k-.5) < .45) for k in range(3))
        put(name, np.where(gl[..., None] > 0, ink, np.array(bg)), .3*(gl > 0), .6, .85)
    GOODS = np.array([(.92, .85, .68), (.88, .5, .18), (.45, .28, .15), (.55, .12, .1), (.3, .45, .2)])     # cream, orange, brown, dark red, a little green
    X, Y = cell("goods"); pick = g.choice(5, (3, 4), p=[.3, .25, .2, .17, .08]); col = GOODS[pick]*g.uniform(.85, 1.1, (3, 4, 1)); i, k = (Y*3).astype(int), (X*4).astype(int); fx, fy = (X*4) % 1, (Y*3) % 1
    pk = (fx > .08)&(fx < .92)&(fy > .06)&(fy < .94); lab = pk&(np.abs(fy-.6) < .12)
    put("goods", np.where(pk[..., None], np.where(lab[..., None], np.where((pick[i, k] == 0)[..., None], np.array(GOODS[2]), np.array((.96, .93, .84))), col[i, k]*(.8+.3*fy)[..., None]), .2), pk*(.6+.4*np.sin(pi*fx)), .3, .7)
    X, Y = cell("cloth"); wv = .5+.25*np.sin(2*pi*X*48)+.25*np.sin(2*pi*Y*72); put("cloth", np.full(X.shape+(3,), .9)*(.94+.06*wv)[..., None], .2*wv, .8, .9)
    X, Y = cell("curtain"); slit = np.abs(X-.5) < .015; r = np.hypot((X-.5)*2, (Y-.45)*3); crest = (r < .5)&~slit; gl = _picture(2, (X-.5)*5, (Y-.45)*7.5)*crest
    put("curtain", np.where(crest[..., None], np.where(gl[..., None] > 0, .1, .9)*np.ones(3), np.array((.07, .08, .13))*(1-.5*slit)[..., None]), .2*crest+.1*~slit, .8, .9)
    X, Y = cell("vending")                                             # drinks machine front filling the cell: rows of red, white, green, yellow drinks, no brands
    win = (X > .06)&(X < .94)&(Y > .3)&(Y < .96); ry, cx = ((Y-.3)/.66*4).astype(int).clip(0, 3), ((X-.06)/.88*5).astype(int).clip(0, 4)
    fy, fx = ((Y-.3)/.66*4) % 1, ((X-.06)/.88*5) % 1; can = win&(fx > .2)&(fx < .8)&(fy > .12)&(fy < .85)
    DR = np.array([(.75, .12, .1), (.93, .93, .9), (.2, .5, .22), (.92, .78, .2)]); cc = DR[(ry+g.randint(0, 4, (4, 5))[ry, cx]) % 4]*(.8+.3*np.sin(pi*fx))[..., None]
    btn = (Y > .22)&(Y < .27)&(((X-.06)/.88*5) % 1 > .35)&(((X-.06)/.88*5) % 1 < .65); slot = (Y > .05)&(Y < .15)&(X > .2)&(X < .8)
    put("vending", np.where(can[..., None], cc, np.where(win[..., None], .1, np.where(btn[..., None], np.array((.9, .3, .2)), np.where(slot[..., None], .08, .86)))), .5*can+.3*btn+.2*~win-.15*slot, .3, .6)
    X, Y = cell("leaves"); h = np.zeros(X.shape)
    for _ in range(140):
        cx, cy, a, R = g.rand(), g.rand(), g.uniform(0, pi), g.uniform(.04, .09); dx, dy = X-cx, Y-cy
        e = ((dx*cos(a)+dy*sin(a))/R)**2+((dy*cos(a)-dx*sin(a))/(.45*R))**2; h = np.maximum(h, np.clip(1-e, 0, 1))
    put("leaves", np.array((.12, .28, .1))+np.array((.15, .2, .08))*h[..., None], h, .6, .85)
    for n, c in FLATS:
        X, Y = cell("flat_"+n); put("flat_"+n, np.full(X.shape+(3,), c if c else T[{"dark_wood": "dark_wood", "wood": "wood", "cream": "cream"}[n]]), np.zeros(X.shape), .7, .7)
    return rgb, hgt, rgh

_SHEET_DONE = []
def kirigaoka_sheet():
    """writes Textures/Kirigaoka_Sheet.png with _Normal and _Rough, and Kirigaoka_Sheet_B.png / _C.png (other wood, plaster and roof tones; they use
    the same normal and roughness maps). Every Kirigaoka building calls this: the files are byte-identical for all of them. Returns the file name."""
    if not _SHEET_DONE:
        rgb, h, r = _sheet(TONES[""]); maps(SHEET, np.dstack([rgb, np.ones(h.shape)]), h, {"normal": .8}, rough=r)
        for t in ("_B", "_C"): write_png(os.path.join(TEX, "Kirigaoka_Sheet%s.png" % t), np.dstack([_sheet(TONES[t])[0], np.ones(h.shape)]))
        _SHEET_DONE.append(1)
    return SHEET
SHEET = "Kirigaoka_Sheet.png"

if __name__ == "__main__":                                             # run after build.py: finish and save
    set_pivot(P["pivot"]); f = os.path.join(ROOT, "Blender", PROP+("_V%d" % VARIANT if P.get("variants", 1) > 1 else "")+"_LOD"*LOD+".blend")
    os.makedirs(os.path.dirname(f), exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=f); print("BUILT", os.path.basename(f))
else:                                                                  # imported by build.py: start from an empty scene
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)

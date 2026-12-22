# Shared helpers: the car's car.json, loading the raw Meshy body, the fit to the A-Chassis (metres, front +Y, origin = DriveSeat), texture sampling.
# Every script gets the car folder as its first argument after "--" (process_car.py does that).
import bpy, numpy as np, glob, os, json, sys
PIPE = os.path.dirname(os.path.abspath(__file__)); ARG = sys.argv[sys.argv.index("--")+1:]
ROOT = os.path.abspath(ARG[0]); CAR = os.path.basename(ROOT); CFG = os.path.join(ROOT, "car.json")
C = json.load(open(CFG, encoding="utf8")) if os.path.exists(CFG) else {}
blend = lambda step: os.path.join(ROOT, "Blender", CAR+"_"+step+".blend")
TEXDIR = os.path.join(ROOT, "Textures")
for d in ("Blender", "Textures"): os.makedirs(os.path.join(ROOT, d), exist_ok=True)
def source(pattern):
    f = sorted(glob.glob(os.path.join(glob.escape(ROOT), "Source", "**", pattern), recursive=True)); assert len(f) == 1, (pattern, "expected one file in Source/, found", f); return f[0]
SEATS = C.get("interior_colour"); SEATS = {"black": (.025, .025, .028)}[SEATS] if isinstance(SEATS, str) else SEATS      # seat colour: "black" or [r, g, b]; without it the library's red
RIMS = C.get("rim_colour"); RIMS = {"chrome": (.8, .8, .82)}[RIMS] if isinstance(RIMS, str) else RIMS      # default rim colour, bright metal: "chrome" or [r, g, b]; without it the library's dark rims
MIRRORS = ["Door_FL_Mirror", "Door_FR_Mirror"] if C.get("mirrors", {}).get("paint") else []                       # mirrors in the body colour: painted parts with an overlay of their own
def arr(m):
    n = len(m.vertices); co = np.empty(n*3); m.vertices.foreach_get('co', co)
    lv = np.empty(len(m.loops), int); m.loops.foreach_get('vertex_index', lv)
    uv = np.empty(len(m.loops)*2); m.uv_layers[0].data.foreach_get('uv', uv)
    return co.reshape(-1, 3), lv.reshape(-1, 3), uv.reshape(-1, 3, 2)
def fit(co, f=None):
    """wheels onto the chassis: one scale from the wheelbase, width and overhangs adjusted (car.json: fit)"""
    f = f or C["fit"]; o = np.empty_like(co); y = np.array(f["y"], float)
    o[:, 0] = co[:, 0]*f["x"]; o[:, 1] = np.interp(co[:, 1], y[:, 0], y[:, 1]); o[:, 2] = (co[:, 2] + f["z"][0])*f["z"][1]
    return o
def load_tex(path):
    i = bpy.data.images.load(path, check_existing=True); w, h = i.size
    a = np.empty(w*h*4, np.float32); i.pixels.foreach_get(a); return a.reshape(h, w, 4)
def sample(tex, uv):
    h, w = tex.shape[:2]
    x = np.clip((uv[..., 0] % 1)*w, 0, w-1).astype(int); y = np.clip((uv[..., 1] % 1)*h, 0, h-1).astype(int)
    return tex[y, x, :3]

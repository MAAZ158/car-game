# Shared helpers: load the raw Meshy body, fit it to the A-Chassis (metres, front +Y, origin = DriveSeat), sample its texture.
import bpy, numpy as np, glob, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))    # Assets/Cars/Kaze_RS_Meshy
def arr(m):
    n = len(m.vertices); co = np.empty(n*3); m.vertices.foreach_get('co', co)
    lv = np.empty(len(m.loops), int); m.loops.foreach_get('vertex_index', lv)
    uv = np.empty(len(m.loops)*2); m.uv_layers[0].data.foreach_get('uv', uv)
    return co.reshape(-1, 3), lv.reshape(-1, 3), uv.reshape(-1, 3, 2)
def fit(co):
    """Wheelbase-locked scale 2.482; x a little wider (body 7.2 studs), overhangs a little shorter (16.5 studs)."""
    o = np.empty_like(co)
    o[:, 0] = co[:, 0]*2.558
    o[:, 1] = np.interp(co[:, 1], [-0.943084, -0.5673, 0.5609, 0.950828], [-2.31, -1.4, 1.4, 2.31])
    o[:, 2] = (co[:, 2] + 0.1645)*2.482
    return o
def load_tex(path):
    i = bpy.data.images.load(path, check_existing=True); w, h = i.size
    a = np.empty(w*h*4, np.float32); i.pixels.foreach_get(a); return a.reshape(h, w, 4)
def sample(tex, uv):
    h, w = tex.shape[:2]
    x = np.clip((uv[..., 0] % 1)*w, 0, w-1).astype(int); y = np.clip((uv[..., 1] % 1)*h, 0, h-1).astype(int)
    return tex[y, x, :3]
TEX = glob.glob(ROOT + r"\Source\**\*_texture.png", recursive=True)[0]

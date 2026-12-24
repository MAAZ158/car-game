# Statue: an invented sports car (no real model), nose up on a rock, half covered by a stone cloth. The shape comes from statue.npz and the baked maps, made once by
# the sculpt_*.py scripts (car.py = the car as formulas, simulated cloth, light mesh, bake); this file only puts them together as the two parts.
import sys, os, shutil; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Pipeline"))
from lib import *
for k in ("", "_Normal", "_Rough"):                                    # Textures/ is not in git: a fresh checkout takes the baked maps back from Export/
    f = "Deal_Statue%s.png" % k
    if not os.path.exists(os.path.join(TEX, f)): shutil.copy(os.path.join(ROOT, "Export", f), TEX)
d = np.load(os.path.join(ROOT, "statue.npz")); v, f, uv, n, g = d["v"], d["f"], d["uv"].reshape(-1, 3, 2), d["n"].reshape(-1, 3, 3), d["g"]
for name, on in (("Statue", g < 3), ("Base", g >= 3)):
    used, idx = np.unique(f[on], return_inverse=True); o = mesh(name, v[used].tolist(), idx.reshape(-1, 3).tolist()); assert len(o.data.polygons) == on.sum(), "faces lost"
    o.data.uv_layers[0].data.foreach_set("uv", uv[on].ravel()); part(name, [o]); o.data.normals_split_custom_set(n[on].reshape(-1, 3).tolist())      # the normals it was baked with

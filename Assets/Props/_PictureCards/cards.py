# Single faces with a picture on them ("cards"), for props built with _Pipeline/quick.py. After `from quick import *`:
#   C = Cards("Art", "art.png", hub=(x, y, z)); C.add([lower left, lower right, upper right, upper left], (x, y, w, h)); ... finish(B); C.build()
# The picture is drawn by <Prop>/art.py (Pillow). Pixels count from its upper left corner. No picture: a plain neon part.
from quick import *
class Cards:
    def __init__(s, name, file=None, hub=(0, 0, .5)):
        s.name, s.hub, s.q = name, Vector(hub), []
        if file:
            im = bpy.data.images.load(os.path.join(ROOT, file)); im.colorspace_settings.name = 'Non-Color'; s.w, s.h = im.size; s.px = np.array(im.pixels[:]).reshape(s.h, s.w, 4)[..., :3]
            m = P["materials"][next(p for p in P["parts"] if p["name"] == name)["material"]]; maps(m["texture"], s.px, None, m)
    def add(s, q, r=None, uv=((0, 0), (1, 0), (1, 1), (0, 1))):
        """corners against the clock seen from the front; r: the piece of the picture"""
        s.q.append(([Vector(p) for p in q], [((r[0]+1+a*(r[2]-2))/s.w, 1-(r[1]+1+(1-b)*(r[3]-2))/s.h) for a, b in uv] if r else [(.5, .5)]*len(q)))
    def thread(s, a, b):
        """3 mm thin hidden triangle; keep it inside solid pieces, it is visible in the open"""
        a, b = Vector(a), Vector(b); s.q.append(([a, b, b+(b-a).orthogonal().normalized()*.003], [(.001, .001)]*3))
    def build(s, ties=None):
        """ties: numbers of the cards that get a thin hidden thread to the hub (all, if left out), so the part is one piece"""
        for i in range(len(s.q)) if ties is None else ties: q, u = s.q[i]; s.q.append(([q[0], s.hub, s.hub+Vector((0, 0, .003))], [u[0]]*3))
        v, f = [], []
        for q, _ in s.q: f.append(list(range(len(v), len(v)+len(q)))); v += q
        o = mesh(s.name, v, f); o.data.uv_layers[0].data.foreach_set("uv", [c for _, u in s.q for t in u for c in t]); part(s.name, [o]); bpy.data.objects[s.name].data.shade_flat()

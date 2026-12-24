import sys, os; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, "..", "_Pipeline"), os.path.join(H, "..", "_PictureCards")]
from cards import *
from math import hypot
colours(red=(200, 34, 34, "gloss"), yellow=(236, 178, 28, "gloss"), blue=(48, 142, 206, "gloss"), green=(44, 146, 66, "gloss"), pink=(222, 104, 152, "gloss"), orange=(226, 112, 30, "gloss"),
        white=(214, 212, 204), back=(196, 196, 190), knob=(232, 229, 218, "gloss"))
# Six machines, three over three, in a white rack. Front -y.
B = Piece("Body"); A = Cards("Art", "art.png", (0, .08, .8)); L = Cards("Lamps", None, (0, .08, .8))
for x in (-.88, .88):
    for y in (-.28, .28): B.box("white", (x-.02, y-.02, 0), (x+.02, y+.02, 1.595))
for z0, z1 in ((.10, .14), (.835, .87), (1.565, 1.6)): B.box("white", (-.895, -.275, z0), (.895, .295, z1))
for i, c in enumerate(("red", "yellow", "blue", "green", "pink", "orange")):
    x, z = (i % 3-1)*.575, (.865, .135)[i//3]; X0, X1 = x-.272, x+.272; f, e = -.25, .27
    B.prism(c, [(f, z), (e, z), (e, z+.66), (-.02, z+.66), (-.02, z+.32), (f, z+.32)], X0, X1, axis="x")
    B.box(c, (X0-.004, f-.012, z+.60), (X1+.004, 0, z+.668))                                              # lid
    kx, kz = x-.272+.544*130/336, z+.32*(1-72/197); B.cyl("knob", (kx, f+.01, kz), (kx, f-.022, kz), .066, 8); B.box("knob", (kx-.056, f-.046, kz-.013), (kx+.056, f-.015, kz+.013))
    A.add([(X0, f-.003, z+.002), (X1, f-.003, z+.002), (X1, f-.003, z+.32), (X0, f-.003, z+.32)], ((i % 3)*340, 608+(i//3)*202, 336, 197))
    P_ = [(X0, -.02)]+[(X0, -.205)]*(i % 3 == 0)+[(X0+.05, f), (X1-.05, f)]+[(X1, -.205)]*(i % 3 == 2)+[(X1, -.02)]; t = [0]      # clear front with slanted corners; no extra side faces between two machines
    for a, b in zip(P_, P_[1:]): t.append(t[-1]+hypot(b[0]-a[0], b[1]-a[1]))
    for a, b, u, w in zip(P_, P_[1:], t, t[1:]): A.add([(*a, z+.32), (*b, z+.32), (*b, z+.602), (*a, z+.602)], (0, (i % 2)*302, 1024, 300), ((u/t[-1], 0), (w/t[-1], 0), (w/t[-1], 1), (u/t[-1], 1)))
    k = 1 if i % 3 == 0 else -1; A.q.append(([(x+k*.272, f-.003, z+.321), (x+k*.222, f, z+.321), (k*.2875 if i % 3 != 1 else -.2875, .15, z+.2)], [(.001, .001)]*3))      # hidden inside the machine: ties window and panel together, ends in the gap to the next one
    L.add([(x-.20, f-.016, z+.612), (x+.20, f-.016, z+.612), (x+.20, f-.016, z+.632), (x-.20, f-.016, z+.632)])        # warm light line in the lid
finish(B); 
for z in (.335, 1.065): A.thread((-.2875, .15, z), (.2875, .15, z))
A.thread((-.2875, .15, .335), (-.2875, .15, 1.065)); A.build([])
for q, _ in L.q[:]: L.thread(q[0] if q[0].x < 0 else q[1], (0, .26, .8))
L.build([]); bpy.data.objects["Body"].data.set_sharp_from_angle(angle=radians(32))
y = np.arange(1024)[::-1, None, None]; write_png(os.path.join(ROOT, "Build", "Shin_CapsuleRack_Art_Emissive.png"), np.broadcast_to((y < 604)*.75, (1024, 1024, 1)))      # only the windows glow

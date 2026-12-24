import sys, os; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, "..", "_Pipeline"), os.path.join(H, "..", "_PictureCards")]
from cards import *
colours(red=(190, 26, 22, "gloss"), dark=(34, 38, 38), steel=(150, 152, 155, "metal"))
# V1 square box on a post, V2 old round one. Front -y.
B = Piece("Body"); A = Cards("Art", "art.png", (0, 0, .7))
def face(x0, x1, z0, z1, y, r): A.add([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], r)
if VARIANT == 1:
    B.box("dark", (-.20, -.25, 0), (.20, .25, .03)); B.box("dark", (-.10, -.10, .02), (.10, .10, .47))
    B.prism("red", [(.20, .45), (.20, 1.20), (-.06, 1.20), (-.06, 1.08), (-.20, .88), (-.20, .45)], -.235, .235, axis="x")
    for x0, x1 in ((-.239, -.215), (.215, .239)): B.box("red", (x0, -.204, .87), (x1, -.04, 1.19))
    B.box("steel", (-.012, -.196, .87), (.012, -.04, 1.19))
    B.prism("red", [(-.25, 1.17), (.25, 1.17), (.25, 1.23), (.215, 1.28), (.13, 1.30), (-.13, 1.30), (-.215, 1.28), (-.25, 1.23)], -.225, .215)
    for x0, x1, u in ((-.215, -.012, 250), (.012, .215, 382)):
        n = Vector((0, -.2, .14)).normalized()*.004; A.add([Vector(p)+n for p in ((x0, -.2, .88), (x1, -.2, .88), (x1, -.06, 1.08), (x0, -.06, 1.08))], (u, 0, 126, 150)); face(x0, x1, 1.08, 1.17, -.064, (u, 154, 126, 66))
    face(-.17, .17, .50, .84, -.204, (0, 0, 240, 240))
    for s in (1, -1): q = [(s*.239, s*a, z) for a, z in ((-.06, .70), (.06, .70), (.06, .82), (-.06, .82))]; A.add(q, (10, 250, 100, 100))
else:
    B.turned("red", [(.236, 0), (.236, .07), (.196, .10), (.19, 1.07), (.258, 1.11), (.258, 1.155), (.225, 1.215), (.13, 1.275), (0, 1.30)], sides=12); c, s = cos(radians(15)), sin(radians(15)); B.v = [Vector((v.x*c-v.y*s, v.x*s+v.y*c, v.z)) for v in B.v]
    B.box("red", (-.095, -.212, .80), (.095, -.10, 1.0)); B.box("red", (-.10, -.216, .36), (.10, -.10, .66)); face(-.095, .095, .80, .998, -.215, (130, 250, 170, 176)); face(-.10, .10, .36, .66, -.219, (310, 250, 200, 262))
    B.prism("red", [(-.10, 1.055), (-.25, 1.005), (-.25, .99), (-.10, .99)], -.11, .11, axis="x")               # little roof over the slot
finish(B); A.build(); bpy.data.objects["Body"].data.set_sharp_from_angle(angle=radians(35))

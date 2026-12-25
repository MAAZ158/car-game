# Ginmon clock building after the owner's picture, mirrored so the glass corner faces the +x street (list rule); clock tower on the front-left corner.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Building"))
from building import *
b = Building(22.40, 22.40, [6.0, 4.8, 4.8], parapet=2.30)
b.face("front", 0, [("stone", 5.2), ("fins", .8), ("door", 3.2), ("fins", .6), ("glass", 7.5, 4), ("fins", .8), ("glass", 4.1, 2)])
b.face("front", "1-2", [("stone", 5.2), ("glass", 1.6, 1), ("panel", 2.0), ("glass", 7.6, 4), ("panel", 2.0), ("glass", 3.8, 2)])
b.face("right", 0, [("glass", 8, 4), ("fins", .8), ("glass", 4, 2), ("stone", 9.4)])
b.face("right", "1-2", [("glass", 8, 4), ("panel", 2.0), ("glass", 3, 2), ("stone", 9.2)])
b.face("left", "0-2", [("stone", 1)]); b.face("back", "0-2", [("win", 1, 4)])
b.room(0, "showroom", colour="red"); b.room(1, "jewellery", "lounge"); b.room(2, "restaurant", "office")
# clock tower: marble shaft from the ground, bronze edge lines, clocks on the front and on the +x side, crown of bronze rods
X0, X1, Y0, TOP = -11.18, -6.0, -11.12, 30.0; cx = (X0+X1)/2
b.body.box("wall", (X0, Y0, 0), (X1, Y0+5.2, TOP))
b.body.box("trim", (X0-.0+.01, Y0-.0+.01, TOP-.02), (X1-.01, Y0+5.19, TOP+.35))                   # bronze cap
for x in (X0+.12, X1-.12): b.light.box(None, (x-.04, Y0-.03, .3), (x+.04, Y0+.01, TOP-.2))       # glowing edge lines
def clock(at, n):
    """clock face: bronze ring, cream dial, dark hands and marks; n = outward direction"""
    a, n = Vector(at), Vector(n); s = Vector((0, 0, 1)).cross(n)
    b.body.cyl("gold", a-n*.02, a+n*.06, 1.75, 16); b.body.cyl("pane_lit", a+n*.05, a+n*.07, 1.55, 16)
    for k in range(4):
        d = Vector((cos(k*pi/2), 0, sin(k*pi/2))) if abs(n.y) > .5 else Vector((0, cos(k*pi/2), sin(k*pi/2)))
        c = a+n*.075+d*1.3; b.body.box("dark", c-Vector((.06, .06, .12))+n*-.01, c+Vector((.06, .06, .12))+n*.01)
    b.body.bar("dark", a+n*.08, a+n*.08+Vector((0, 0, .95)), .08, .02); b.body.bar("dark", a+n*.08, a+n*.08+s*.7, .08, .02)
clock((cx, Y0, 25.0), (0, -1, 0)); clock((X1, Y0+2.6, 25.0), (1, 0, 0))
for i, (u, v, h) in enumerate([(.6, .6, 3.2), (1.6, .5, 2.4), (2.6, .7, 3.5), (3.6, .5, 2.6), (4.5, .8, 3.0), (1.1, 1.6, 2.8), (2.1, 1.5, 3.3), (3.1, 1.7, 2.2), (4.1, 1.5, 3.1), (2.6, 2.6, 2.5)]):
    b.body.cyl("gold", (X0+u, Y0+v, TOP+.3), (X0+u, Y0+v, min(TOP+.3+h, 33.55)), .09, 6)
b.finish()

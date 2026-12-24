import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Pipeline"))
from quick import *
colours(paint=(230, 231, 230, "gloss"), box=(222, 223, 221), trim=(150, 153, 157, "metal"), glass=(44, 50, 55, "gloss"), tyre=(22, 22, 22), hub=(160, 162, 166, "metal"), black=(34, 35, 37),
        grille=(60, 62, 66, "slats"), line=(120, 122, 125), orange=(232, 120, 20, "gloss"), frame=(46, 47, 50, "metal"), seat=(70, 72, 76))
B, L, T = Piece("Body"), Piece("Lamps"), Piece("TailLamps")
# length along y, front at -y
AX, WR, F = (-1.72, 1.62), .40, -3.02                                  # axles, wheel radius, front of the cab
def slab(P, c, q, d=.012):
    """flat plate on the four points q, d thick to both sides of them"""
    q = [Vector(p) for p in q]; m = (q[1]-q[0]).cross(q[3]-q[0]).normalized()*d; P.solid(c, [p-m for p in q]+[p+m for p in q], [(0, 1, 2, 3), (4, 5, 6, 7)]+[(i, (i+1) % 4, (i+1) % 4+4, i+4) for i in range(4)])
# ---- cab: lower half with the wheel arch, upper half leaning in
B.prism("paint", [(F+.02, .52), *[(AX[0]+.52*cos(a), .42+.52*sin(a)) for a in np.linspace(pi-.2, .2, 8).tolist()], (-1.02, .52), (-1.02, 1.50), (-2.80, 1.50), (-2.95, 1.36), (F, .95)], -.98, .98, axis="x")
lo, hi = [(-.975, -2.80), (.975, -2.80), (.975, -1.02), (-.975, -1.02)], [(-.87, -2.30), (.87, -2.30), (.87, -1.06), (-.87, -1.06)]
B.solid("paint", [(x, y, 1.49) for x, y in lo]+[(x, y, 2.36) for x, y in hi]+[(x*.90, y+(.10 if y < -2 else -.05), 2.43) for x, y in hi], [(0, 1, 2, 3), (8, 9, 10, 11)]+[(i+k, (i+1) % 4+k, (i+1) % 4+4+k, i+4+k) for k in (0, 4) for i in range(4)])
wf = lambda x, t: (x*(1-t)*.975+x*t*.87, -2.80+.50*t, 1.49+.87*t); ws = lambda s, u, t: (s*(.975-.105*t), (-2.80+.50*t)*(1-u)+(-1.02-.04*t)*u, 1.49+.87*t)      # points on the windscreen and on a side of the upper cab
slab(B, "black", [wf(-.95, .04), wf(.95, .04), wf(.95, .93), wf(-.95, .93)]); slab(B, "glass", [wf(-.90, .09), wf(.90, .09), wf(.90, .88), wf(-.90, .88)], .020)
for s in (1, -1):
    slab(B, "glass", [ws(s, .16, .05), ws(s, .80, .05), ws(s, .80, .84), ws(s, .16, .84)], .014); slab(B, "black", [ws(s, .30, .05), ws(s, .325, .05), ws(s, .325, .84), ws(s, .30, .84)], .020)
    q = wf(s*.12, .06), wf(s*.62, .13); B.bar("black", (q[0][0], q[0][1]-.03, q[0][2]+.01), (q[1][0], q[1][1]-.03, q[1][2]+.01), .02)      # wipers
    for y, z0, z1 in ((-2.42, .98, 1.49), (-1.16, .56, 1.49)): B.box("line", (s*.97, y-.006, z0), (s*.986, y+.006, z1))                       # door seams
    B.box("black", (s*.97, -1.36, 1.28), (s*.998, -1.20, 1.33)); B.box("grille", (s*.97, -1.13, .84), (s*.99, -1.04, 1.02))                 # handle, vent
    B.bar("black", (s*.96, -2.62, 1.62), (s*1.09, -2.70, 1.72), .03); B.box("black", (s*1.03, -2.74, 1.58), (s*1.14, -2.67, 1.90))           # mirrors
    # front lights, bumper corner lights
    B.box("orange", (s*.84, F-.022, .96), (s*.988, F+.16, 1.17)); L.box(None, (s*.55, F-.030, .98), (s*.81, F+.10, 1.15)); L.link((s*.55, F+.10, .98), (0, F+.08, .97))
    B.box("orange", (s*.60, F-.088, .62), (s*.76, F-.05, .69))
B.box("black", (-.99, F-.012, .94), (.99, F+.12, 1.19)); B.box("grille", (-.48, F-.030, .98), (.48, F, 1.15))
B.box("black", (-1.0, F-.075, .48), (1.0, F+.22, .82)); B.box("line", (-.18, F-.090, .53), (.18, F-.06, .67)); B.box("line", (-.80, F+.055, 1.335), (.80, F+.09, 1.345))
# ---- box
X, Y0, Y1, Z0, Z1, t = 1.06, -.92, 3.02, .88, 2.98, .035
B.box("box", (-X, Y0, Z0), (X, Y1, Z1))
for s in (1, -1):
    for z in (Z0, Z1): B.box("trim", (s*(X-t), Y0-.012, z-t if z > 2 else z-.02), (s*(X+.015), Y1+.012, z+.02 if z > 2 else z+t+.03))
    for y in (Y0, Y1): B.box("trim", (s*(X-t), y-.018 if y < 0 else y-t, Z0), (s*(X+.018), y+t if y < 0 else y+.018, Z1))
for y0, y1 in ((Y0-.012, Y0+t), (Y1-t, Y1+.012)):
    for z0, z1 in ((Z1-t, Z1+.018), (Z0-.018, Z0+t)): B.box("trim", (-X, y0, z0), (X, y1, z1))
# rear doors: gap, locking bars, handles, hinges
B.box("line", (-.012, Y1-.01, Z0+.04), (.012, Y1+.010, Z1-.04))
for s in (1, -1):
    B.cyl("trim", (s*.15, Y1+.035, Z0+.02), (s*.15, Y1+.035, Z1-.02), .017, 6); B.box("trim", (s*.12, Y1-.01, 1.45), (s*.42, Y1+.055, 1.49)); B.box("trim", (s*.12, Y1-.01, 1.38), (s*.18, Y1+.05, 1.56))
    for z in (1.05, 1.95, 2.72): B.box("trim", (s*.12, Y1-.01, z-.03), (s*.18, Y1+.05, z+.03))
    for z in (1.18, 2.62): B.box("trim", (s*.80, Y1-.01, z-.035), (s*(X+.03), Y1+.03, z+.035))
# ---- frame, tank, guards, wheels
B.box("black", (-.3, F+.04, .70), (.3, F+.15, 1.0))      # hidden, joins bumper and grille
B.box("frame", (-.42, F+.1, .50), (.42, 2.98, .87)); B.box("frame", (-.95, -.60, .74), (.95, -.50, .885)); B.box("frame", (-.95, 2.35, .74), (.95, 2.45, .885)); B.box("frame", (-.95, .55, .74), (.95, .65, .885))
for s in (1, -1):
    B.box("frame", (s*.90, -.70, .50), (s*.95, .95, .58)); B.box("frame", (s*.91, -.58, .5), (s*.94, -.52, .80)); B.box("frame", (s*.91, .57, .5), (s*.94, .63, .80))
    B.prism("black", [(AX[1]+r*cos(a), .42+r*sin(a)) for r, A in ((.50, np.linspace(.2, pi-.2, 6)), (.47, np.linspace(pi-.2, .2, 6))) for a in A.tolist()], s*.62, s*1.0, axis="x")      # rear mudguards
    B.box("black", (s*.64, 2.33, .28), (s*.98, 2.36, .80))
B.box("trim", (.40, -.40, .55), (.86, .15, .80)); B.box("line", (-.86, -.42, .55), (-.40, .30, .82))
for y in AX:
    for s in (-1, 1):
        w = (.66, .92) if y < 0 else (.58, .96); B.cyl("tyre", (s*w[0], y, WR), (s*w[1], y, WR), WR, 16); B.cyl("hub", (s*(w[1]-.02), y, WR), (s*(w[1]+.015), y, WR), .24, 14); B.cyl("black", (s*w[1], y, WR), (s*(w[1]+.03), y, WR), .09, 8)
for y in AX: B.box("frame", (-.70, y-.06, .34), (.70, y+.06, .52))
# ---- rear bumper and lights
B.box("frame", (-1.0, 2.94, .52), (1.0, 3.04, .66)); B.box("frame", (-.40, 2.80, .55), (.40, 3.0, .87)); B.box("line", (-.18, 2.98, .68), (.18, 3.02, .82))
for s in (1, -1):
    B.box("black", (s*.52, 2.86, .66), (s*1.0, 2.97, .87)); T.box(None, (s*.66, 2.94, .69), (s*.82, 3.0, .84)); B.box("orange", (s*.82, 2.94, .69), (s*.97, 3.0, .84)); B.box("box", (s*.55, 2.94, .69), (s*.66, 3.0, .84))
    T.box(None, (s*.86, Y1-.01, Z1-.12), (s*.99, Y1+.035, Z1-.07)); L.box(None, (s*.78, Y0-.040, Z1-.09), (s*.90, Y0+.01, Z1-.04))             # small marker lights
finish(B, L, T)
bpy.data.objects["Body"].data.set_sharp_from_angle(angle=radians(24))      # panels stay flat, wheels round

import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Pipeline"))
from quick import *
colours(steel=(112, 72, 56, "metal"), yellow=(205, 160, 45), concrete=(128, 118, 92, "concrete"), dark=(60, 56, 54, "metal"))
B, L, R = Piece("Body"), Piece("Lamps"), Piece("Beacon")
W = .28                                                                  # bar thickness
a = lambda z: .85 if z >= 17 else 2.85-2.0*(z-.5)/16.5                   # leg distance from the middle at height z
sx = (-1, 1)
for i in sx:
    for j in sx:
        B.box("concrete", (i*2.85-.45, j*2.85-.45, 0), (i*2.85+.45, j*2.85+.45, .6))       # feet
        B.bar("steel", (i*2.85, j*2.85, .5), (i*.85, j*.85, 17.1), W)                     # lower legs, leaning in
        B.bar("steel", (i*.85, j*.85, 17), (i*.85, j*.85, 34.8), W)                       # upper legs
def face(k, z0, z1, flip):
    """one diagonal on side k (0..3) from z0 to z1"""
    p, q = (-a(z0), a(z1)) if flip else (a(z0), -a(z1))
    for_xy = lambda u, v, z: [(u, -a(z), z), (a(z), u, z), (-u, a(z), z), (-a(z), -u, z)][k]
    B.bar("steel", for_xy(p, 0, z0), for_xy(q, 0, z1), W*.8)
for k in range(4):
    face(k, .6, 9, k % 2); face(k, 9, 17, 1-k % 2); face(k, 17, 24.5, k % 2); face(k, 24.5, 33.5, 1-k % 2)
    z = 9; c = [(-a(z), -a(z)), (a(z), -a(z)), (a(z), a(z)), (-a(z), a(z))]
    B.bar("steel", (*c[k], z), (*c[(k+1) % 4], z), W*.8)                                  # ring at 9 m
for z, Ln in ((18.5, 9.1), (24.5, 9.1), (30.5, 8.0)):                                     # cross arms
    for j in sx:
        B.bar("steel", (-Ln, j*.85, z), (Ln, j*.85, z), W)                                # bottom chords
        B.bar("yellow", (-Ln+.4, j*1.0, z+1.0), (Ln-.4, j*1.0, z+1.0), .08)               # railings
        for i in sx: B.bar("steel", (i*.85, j*.85, z+2.4), (i*Ln, j*.85, z+.06), W*.8)    # sloped top chords
    for i in sx:
        B.bar("dark", (i*Ln, -1.0, z), (i*Ln, 1.0, z), W)                                 # tip beams
        L.box(None, (i*Ln-.3, -.3, z-.9), (i*Ln+.3, .3, z-.1))                            # hanging lamps
B.box("dark", (-1.05, -1.05, 34.5), (1.05, 1.05, 35.1))                                   # top cap
R.cyl(None, (0, 0, 35.05), (0, 0, 36.4), .3, 6)
finish(B, L, R)

# Tekko pipe rack after Maaz's picture: four coloured pipes on a rusty steel frame, yellow walkway with railing, warm lamps. Pipes run along X, flush with both ends.
# V1: one frame in the middle. V2: spans a street, legs only at its ends, 10.60 free below, 17.90 free between the legs.
# shortcut: the list wants V1 and V2 to join each other, but V1 (11.20 high) cannot carry the pipes above V2's 10.60 clearance; both keep the same pipe layout, each at its own height.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Pipeline"))
from quick import *
colours(rust=(112, 72, 50, "metal"), steel=(92, 90, 86, "metal"), concrete=(150, 145, 136, "concrete"), yellow=(212, 165, 40),
        red=(146, 58, 42), ochre=(196, 146, 50), teal=(52, 98, 98), grey=(128, 122, 112), dark=(40, 38, 36))
B, L = Piece("Body"), Piece("Lamps")
V1 = VARIANT == 1
HX = 4.76 if V1 else 10.08; Z0 = 9.25 if V1 else 10.75; TOP = 11.20 if V1 else 12.60     # half length, top of the deck beams, height
YP, YW = 1.0, 2.40                                                     # pipe frame at y = +-1.0, walkway out to y = 2.40 (back side)

# ---- pipes: two rows of two, the same in both versions, flush with both ends so they join
for (y, z), c in zip(((-.5, Z0+.37), (.5, Z0+.37), (-.5, Z0+1.07), (.5, Z0+1.07)), ("teal", "grey", "red", "ochre")):
    B.cyl(c, (-HX, y, z), (HX, y, z), .38, 10)
# ---- deck: beams along X under the pipes and under the walkway, posts and cross beams round the pipes
for y in (-YP, YP, YW-.08): B.box("rust", (-HX, y-.09, Z0-.16), (HX, y+.09, Z0+.01))
posts = (-3.6, -1.3, 1.3, 3.6) if V1 else (-9.5, -3.2, 3.2, 9.5)
for x in posts:
    B.box("rust", (x-.08, -YP-.10, Z0-.36), (x+.08, YW+.02, Z0-.15))                       # cross beam
    B.box("rust", (x-.10, -YP+.05, Z0-.17), (x+.10, YP-.05, Z0+.02))                       # saddle the pipes lie on
    for y in (-YP, YP): B.box("rust", (x-.07, y-.07, Z0-.02), (x+.07, y+.07, Z0+1.74))      # posts round the pipes
    B.box("rust", (x-.07, -YP-.07, Z0+1.72), (x+.07, YP+.07, Z0+1.84))                      # top tie
B.box("steel", (-HX+.02, YP+.08, Z0-.02), (HX-.02, YW, Z0+.03))                             # walkway grating
# ---- yellow railing along the walkway, lamps on posts
rail = (-3.6, 0.0, 3.6) if V1 else (-9.5, -4.8, 0.0, 4.8, 9.5)
for x in rail: B.box("yellow", (x-.03, YW-.06, Z0+.02), (x+.03, YW, Z0+1.05))
for z in (Z0+.55, Z0+1.02): B.box("yellow", (-HX+.02, YW-.065, z-.025), (HX-.02, YW+.005, z+.025))
for x in ((-3.6, 3.6) if V1 else (-9.5, 0.0, 9.5)):
    B.box("yellow", (x-.035, YW-.06, Z0+1.0), (x+.035, YW, TOP-.25)); B.box("dark", (x-.13, YW-.16, TOP-.27), (x+.13, YW+.0, TOP-.21))
    L.box(None, (x-.10, YW-.14, TOP-.22), (x+.10, YW-.02, TOP-.01))
# ---- legs: V1 one frame in the middle, V2 a tower at each end; X bracing, concrete feet, small wall lamps
def tower(xa, xb):
    for x in (xa, xb):
        for y in (-2.12, 2.12):
            B.box("concrete", (x-.32, y-.30, -.02), (x+.32, y+.30, .40)); B.box("rust", (x-.13, y-.13, .38), (x+.13, y+.13, Z0-.15))
        B.bar("steel", (x, -2.12, .6), (x, 2.12, Z0-.6), .09); B.bar("steel", (x, 2.12, .6), (x, -2.12, Z0-.6), .09)              # X in the frame
    for y in (-2.12, 2.12): B.bar("steel", (xa, y, .6), (xb, y, Z0-.6), .09); B.bar("steel", (xb, y, .6), (xa, y, Z0-.6), .09)
    for y in (-2.12, 2.12): B.box("rust", (xa-.13, y-.13, Z0-.40), (xb+.13, y+.13, Z0-.14))                                      # top beam of the tower
    B.box("rust", (xa-.10, -2.20, Z0-.40), (xa+.10, 2.20, Z0-.14)); B.box("rust", (xb-.10, -2.20, Z0-.40), (xb+.10, 2.20, Z0-.14))
    for x in (xa, xb): B.box("dark", (x-.09, -2.40, 3.0), (x+.09, -2.25, 3.3)); L.box(None, (x-.07, -2.47, 3.03), (x+.07, -2.38, 3.27))
if V1: tower(-1.3, 1.3)
else:  tower(-9.80, -9.10); tower(9.10, 9.80)                         # inner faces at +-8.97: 17.9 free between the legs
n = sum(len(f)-2 for p in (B, L) for f in p.f); assert n <= (900 if V1 else 1300), n
finish(B, L)

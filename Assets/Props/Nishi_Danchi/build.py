import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Pipeline"))
from quick import *
import quick, random
u, v = quick._u, quick._v
def winrow(s):                                                    # a 7 m strip: two flats, each a balcony door and a wide window (v runs 0..0.31 on the strip)
    f = (u*2) % 1; door = (f > .06) & (f < .24) & (v > .02) & (v < .29); win = (f > .34) & (f < .92) & (v > .09) & (v < .27)
    mull = win & (np.abs(f-.63) < .012); pane = (door | win) & ~mull
    return (np.where(pane, np.where(door, .42, .26), 1.0)+.04*quick._noise(s, 6, 6), np.where(pane, 0., 1.), .45, 0)
def bars(s):                                                      # railing: top and bottom rail, upright bars between
    rail = (v < .04) | (v > .27) | (((u*24) % 1) < .32)
    return (np.where(rail, 1.0, .30), np.where(rail, 1., 0.), .5, .4)
quick.PATTERNS["winrow"], quick.PATTERNS["bars"] = winrow, bars
colours(wall=(204, 198, 180, "concrete"), slab=(186, 180, 164, "concrete"), base=(140, 136, 126, "concrete"), roof=(150, 148, 142, "concrete"),
        win=(176, 178, 174, "winrow"), rail=(150, 152, 150, "bars"), dark=(46, 50, 54), tank=(214, 206, 184, "metal"), steel=(96, 98, 100, "metal"),
        hut=(150, 156, 160, "slats"), blue=(70, 96, 150), white=(226, 224, 214), pink=(200, 120, 120), green=(70, 110, 52), ac=(214, 214, 206), door=(120, 96, 80))
B, L = Piece("Body"), Piece("Lamps")
random.seed(4)
X, YF, YB, TOP = 23.6, -3.6, 3.4, 13.6
fz = lambda i: .4+i*2.62                                          # floor level of storey i
B.box("wall", (-X, YF, 0), (X, YB, TOP))                          # main block
B.box("base", (-X-.05, YF-.05, 0), (X+.05, YB+.05, .4))           # plinth
for y0, y1 in ((YF-.05, YF+.15), (YB-.15, YB+.05)): B.box("slab", (-X-.03, y0, TOP-.05), (X+.03, y1, TOP+.4))   # parapet
for i in (-1, 1): B.box("slab", (i*(X-.15), YF, TOP-.05), (i*(X+.05), YB, TOP+.4))
# front: balconies along the whole front
for i in range(5):
    z = fz(i)
    B.box("slab", (-21.1, -4.85, z-.15), (21.1, YF+.02, z))                                    # balcony slab
    for j in range(6): B.box("win", (-21+7*j, YF-.03, z+.1), (-14+7*j, YF+.02, z+2.3))         # doors and windows
    for k in range(12):
        x = -21+3.5*k
        B.box("rail", (x+.08, -4.85, z), (x+3.42, -4.76, z+1.05))                              # railing
        if random.random() < .25: L.box(None, (x+1.19, YF-.05, z+.42), (x+3.22, YF+.0, z+1.94))   # lit window
        r = random.random()
        if r < .22:                                                                             # laundry on a pole
            B.bar("steel", (x+.05, -4.3, z+2.05), (x+3.45, -4.3, z+2.05), .04)
            for m, c in enumerate(random.sample(["blue", "white", "pink", "white", "blue"], 3)): B.box(c, (x+.5+m*.9, -4.33, z+1.3), (x+1.0+m*.9, -4.27, z+2.04))
        elif r < .40: B.box("green", (x+2.8, -4.7, z), (x+3.3, -4.2, z+.7))                     # plants
        if random.random() < .35: B.box("ac", (x+.3, YF-.32, z), (x+1.05, YF+.01, z+.55))       # wall unit on the balcony
for k in range(13): B.box("slab", (-21+3.5*k-.1, -4.9, .25), (-21+3.5*k+.1, YF+.02, TOP))       # dividers between the flats
for i in range(5):                                                                              # small windows at the ends and on the sides
    z = fz(i)
    for s in (-1, 1):
        B.box("dark", (s*21.8-.5, YF-.03, z+.9), (s*21.8+.5, YF+.02, z+1.9))
        B.box("dark", (s*(X-.02), -.6, z+.9), (s*(X+.03), .6, z+1.9))
        B.box("win", (-21+7*(0 if s < 0 else 5), YB-.02, z+.1), (-14+7*(0 if s < 0 else 5), YB+.03, z+2.3))
    for j in range(1, 5): B.box("win", (-21+7*j, YB-.02, z+.1), (-14+7*j, YB+.03, z+2.3))       # back windows
    if i in (1, 3): L.box(None, (-19.8+14*(i == 3), YB+.02, z+.6), (-17.8+14*(i == 3), YB+.06, z+1.9))
# back: three stairwells
for c in (-14, 0, 14):
    B.box("wall", (c-1.5, YB-.02, 0), (c+1.5, 4.9, 14.6)); B.box("slab", (c-1.6, YB-.02, 14.55), (c+1.6, 4.95, 14.75))
    for i in range(5): B.box("dark", (c-.9, 4.88, fz(i)+1.0), (c+.9, 4.93, fz(i)+2.2))
    B.box("door", (c-.6, 4.88, 0), (c+.6, 4.94, 2.1)); L.box(None, (c-.15, 4.88, 2.3), (c+.15, 5.0, 2.45))
for s in (-1, 1):
    for y in (YF+.2, YB-.2): B.bar("steel", (s*(X+.06), y, .3), (s*(X+.06), y, TOP+.1), .12)   # drainpipes
# roof: two water tanks on stands, pump hut, pipes
for x in (-9, 9):
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): B.bar("steel", (x+a*.85, b*.85, TOP-.02), (x+a*.7, b*.7, 15.0), .1)
    B.box("steel", (x-1.0, -1.0, 14.95), (x+1.0, 1.0, 15.1))
    B.cyl("tank", (x, 0, 15.08), (x, 0, 16.3), .85, 12); B.cyl("tank", (x, 0, 16.28), (x, 0, 16.8), .87, 12, .2)
    B.bar("steel", (x+.6, .6, 15.6), (x+.6, .6, TOP-.02), .08); B.bar("steel", (x+.6, .6, TOP+.05), (-1.65*(x/abs(x)), .6, TOP+.05), .08)
B.box("hut", (-1.6, -1.0, TOP-.02), (1.6, 1.4, 15.2)); B.box("roof", (-1.75, -1.15, 15.18), (1.75, 1.55, 15.3))
t = sum(len(f)-2 for p in (B, L) for f in p.f); assert t <= 5000, t
finish(B, L)

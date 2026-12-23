# Shinbaya no. 6, the glass tower, after Maaz's picture: wide base with pale fins, glass shaft with a light line up the middle, smaller glass storeys on top. Metres, front -Y. DRAFT sheet: see _ShinTowers/tower.py.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_ShinTowers"))
from walls import *
BASE, SHAFT, CROWN = 11.20, 8.55, 6.60                                 # half widths
TOP, Z1, Z2 = 106.40, SHOP+3*FLOOR, SHOP+3*FLOOR+22*FLOOR+.7           # Z1: the shaft starts, Z2: the shaft's roof
Hub.LEVELS, Hub.ROOF = (8, 24, 38, 52, 66, 80, 90, 102), 105.70
sheet(); rnd = random.Random(6); B, L, SH, A, C = Faces(), Hub(), Hub(), Hub(), Hub()
def strips(w, half, n, z0, floors, dark=()):      # lit windows, neighbours joined; dark: panes that stay off
    p = 2*half/n
    for f in range(floors):
        i = rnd.randint(0, 3)
        while i < n:
            j = min([n, i+rnd.choice((1, 2, 2, 3, 4, 6))]+[d for d in dark if d > i])
            if i not in dark: glow(L, w, -half+i*p+.05, -half+j*p-.05, z0+f*FLOOR+1.0, z0+f*FLOOR+3.44, .04)
            i = j+rnd.randint(2, 5)
# base: glass set back behind the fins, one pane a bay
G = BASE-.35; bw = 2*BASE/10
for k, w in enumerate(square(G)):
    quad(B, w, -G, G, 0, SHOP, 0, "stone", (0, 0, 1, .25)); quad(B, w, -G, G, SHOP, Z1, 0, "glass", (0, 0, 10/12, 3/5))
    for i in range(1, 10): u = -BASE+i*bw; box(B, w, u-.36, u+.36, 5.0 if (k, i) == (0, 5) else .44, 14.52, 0, .33, "metal", "bt")
    for u, s in ((-BASE, "l"), (BASE-.62, "r")): box(B, w, u, u+.62, .44, 14.52, 0, .35, "metal", "bt"+s)
    for f in range(3):
        for i in range(10):
            if rnd.random() < .4: u = -BASE+i*bw; glow(L, w, u+.40 if i else u+.66, u+bw-.40 if i < 9 else u+bw-.66, SHOP+f*FLOOR+1.0, SHOP+f*FLOOR+3.44, .04)
    for i in range(10):
        a, b = -BASE+i*bw+(.40 if i else .66), -BASE+(i+1)*bw-(.40 if i < 9 else .66)
        if k == 0 and i in (4, 5): continue
        if k == 0 or (k != 2 and i in ((0, 1, 2, 3, 6, 7) if k == 1 else (9, 8, 7, 6, 3, 2))): glow(SH, w, a, b, .55, 3.75, .04); continue
        n = {2: ("vent", "shutter", "shutter", "shutter", "door", "door", "vent", "shutter", "shutter", "vent")}.get(k, ("shutter", "shutter", "door", "vent", "door", "door", "vent", "door", "shutter", "shutter"))[i]
        box(B, w, a, b, 1.4 if n == "vent" else .44, 3.0 if n != "shutter" else 3.5, -.01, .06, "dark", front=n)
ring(B, G, 0, .45, 0, .35, "metal", bot=False); ring(B, G, 3.85, 4.15, 0, .20, "dark"); ring(B, G, 14.50, 15.70, 0, .45, "metal", top=False)
for w in square(BASE-.4): B.add([w(-BASE+.4, 15.7), w(BASE-.4, 15.7), w(BASE+.1, 15.7, .5), w(-BASE-.1, 15.7, .5)], [cell("metal", a, b*.1) for a, b in Q4], Z)
deck(B, BASE-.4, 14.90, .80, SHAFT)
# door in the two middle bays, flat roof over it above 5 m
w = square(G)[0]; glow(SH, w, -1.86, 1.86, .10, 3.75, .04)
for u in (-.93, 0, .93): box(B, w, u-.05, u+.05, .05, 3.86, 0, .13, "dark", "bt")
box(B, w, -1.88, 1.88, 2.70, 2.82, 0, .14); box(B, w, -.26, .26, 1.0, 1.45, .10, .20, "metal")
box(B, w, -3.6, 3.6, 5.03, 5.32, 0, 1.46, "metal"); tube(A, w, -3.6, 3.6, 5.11, 5.24, 1.46, 1.52)
# shaft: 12 panes by 22 floors a side, pale posts and shelves
S4, p = square(SHAFT), 2*SHAFT/12
for k, w in enumerate(S4):
    for i in range(0, 22, 5): n = min(5, 22-i); quad(B, w, -SHAFT, SHAFT, Z1+i*FLOOR, Z1+(i+n)*FLOOR, 0, "glass", (0, 0, 1, n/5) if k % 2 == 0 else (1, 0, 0, n/5))
    posts = (4, 8) if k % 2 == 0 else (2, 10)
    for j in posts: box(B, w, -SHAFT+j*p-.30, -SHAFT+j*p+.30, 14.9, Z2-.68, 0, .34, "metal", "bt")
    for s in (1, -1): a, b = sorted((s*(SHAFT+.25), s*(SHAFT-.22))); box(B, w, a, b, 14.9, Z2-.68, -.25 if k % 2 else 0, .25, "metal", "bt")
    for j in range(1, 12):
        if j not in posts and (k % 2 or j != 6): box(B, w, -SHAFT+j*p-.05, -SHAFT+j*p+.05, 14.9, Z2-.68, 0, .09, "metal", "bt")
    bays = ((-SHAFT+.2, -SHAFT+4*p-.28), (SHAFT-4*p+.28, SHAFT-.2)) if k % 2 == 0 else ((-SHAFT+.2, -SHAFT+2*p-.28), (SHAFT-2*p+.28, SHAFT-.2))
    for i, (a, b) in enumerate(bays):
        f = 2+i
        while f < 22: box(B, w, a, b, Z1+f*FLOOR-.13, Z1+f*FLOOR+.13, 0, .42, "metal", "lr"); f += rnd.choice((1, 3, 3, 4, 5) if k % 2 == 0 else (4, 5, 6))
    strips(w, SHAFT, 12, Z1, 22, (4, 5, 6, 7) if k % 2 == 0 else ())
    if k % 2 == 0: box(B, w, -.48, .48, 14.9, Z2-.68, 0, .12, "dark", "bt"); tube(A, w, -.27, .27, 15.8, Z2-.95, .12, .30)      # the light line
ring(B, SHAFT, Z2-.70, Z2+.80, 0, .40, "metal", top=False)
for w in square(SHAFT): B.add([w(-SHAFT, Z2+.8), w(SHAFT, Z2+.8), w(SHAFT+.4, Z2+.8, .4), w(-SHAFT-.4, Z2+.8, .4)], [cell("metal", a, b*.1) for a, b in Q4], Z)
deck(B, SHAFT, Z2, .80, CROWN)
# storeys on top, light line right under the roof edge
for k, w in enumerate(square(CROWN)):
    quad(B, w, -CROWN, CROWN, Z2, Z2+13.0, 0, "glass", (0, 0, 9/12, 13/17.5) if k % 2 == 0 else (9/12, 0, 0, 13/17.5)); strips(w, CROWN, 9, Z2, 3)
for z in (Z2+3.5, Z2+7.0, Z2+10.5): ring(B, CROWN, z-.16, z+.16, 0, .22)
ring(B, CROWN, 105.30, TOP, 0, .32, "metal", top=False)
for w in square(CROWN-.3): B.add([w(-CROWN+.3, TOP), w(CROWN-.3, TOP), w(CROWN+.32, TOP, .62), w(-CROWN-.32, TOP, .62)], [cell("metal", a, b*.1) for a, b in Q4], Z)
for w in square(CROWN): tube(C, w, -CROWN-.26, CROWN+.26, 104.98, 105.26, 0, .26)
deck(B, CROWN-.3, 105.70, .70); unit(B, -4.6, -1.6, 1.0, 4.0, 105.7, 1.7, "fan"); unit(B, 1.0, 4.6, 1.2, 4.2, 105.7, 2.3); unit(B, 1.4, 3.4, -4.2, -2.2, 105.7, 1.3, "fan")
for F in (L, SH, A, C): F.chain()
check(B, L, SH, A, C, hx=BASE, hy=BASE, h=TOP)
finish_(Body=B, Windows=L, Shops=SH, Neon_A=A, Neon_B=C)

# Kaiko_Bridge: the suspension bridge at the docks, after Maaz's five pictures; length, road width and road heights from the map (KAIKO_BRIDGE_DIMENSIONS.md on map-v2).
# Everything here is in studs with the water at z 0, like that document; V() turns it into metres with the seabed at 0. South (the low end) is -Y. Two halves, S and N: Roblox allows 2,048 studs a part.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_KiriParking"))
import parking
from parking import *
K, BED, WM, SHEET_K, SHEET_R = .28, -30, 20.0, "Kaiko_Steel.png", "Kaiko_Road.png"
ROAD = [8.10, 9.78, 11.46, 13.13, 14.72, 16.40, 17.98, 19.56, 21.13, 22.62, 24.10, 25.58, 26.96, 28.32, 29.63, 30.85, 32.05, 33.11, 34.16, 35.21, 36.10, 36.99, 37.78, 38.41, 39.04, 39.57, 40.09, 40.51, 40.77, 41.00, 41.10, 41.20, 41.20, 41.10, 40.90, 40.67, 40.32, 39.86, 39.39, 38.79, 38.13, 37.41, 36.62, 35.81, 34.85, 33.90, 32.85, 31.79, 30.60, 29.39, 28.17, 26.95, 25.63, 24.22, 22.88, 21.48, 20.02, 18.55, 17.13, 15.68, 14.20]      # road top at the 61 joints, south to north, from the map's roads.json
ROWS = {"steel": (0, 200), "girder": (204, 130), "rib": (338, 110), "cable": (452, 60), "conc": (516, 240), "plate": (760, 160), "dark": (924, 60)}
COL = {"steel": (.72, .73, .735), "girder": (.68, .69, .70), "rib": (.63, .63, .62), "cable": (.62, .63, .635), "conc": (.62, .615, .595), "plate": (.55, .56, .565), "dark": (.16, .165, .17)}
def S(s, a, b): y, h = ROWS[s]; return (a/WM, (y+2+min(max(b, 0), 1)*(h-4))/1024)
kit.S = parking.S = S
V = lambda x, y, z: Vector((x*K, y*K, (z-BED)*K)); PAN = 2533.4/60; Yj = lambda j: -1266.7+PAN*j; TOP, LOW, CHORD = 226, 62, 18      # panel length; cable at the tower tops, cable at the middle, side truss above the road

def sheets():
    n = 1024; col, hgt, rgh = np.ones((n, n, 4)), np.full((n, n), .5), np.full((n, n), .5); g = np.random.RandomState(7); x = (np.arange(n)+.5)[None]
    def soft(h, w, gy, gx, seed): r = np.random.RandomState(seed).rand(gy+1, gx); fy, fx = np.arange(h)/h*gy, np.arange(w)/w*gx; a, b = fy.astype(int), fx.astype(int); ty, tx = (fy-a)[:, None], (fx-b)[None]; c = (b+1) % gx; return (r[a][:, b]*(1-tx)+r[a][:, c]*tx)*(1-ty)+(r[a+1][:, b]*(1-tx)+r[a+1][:, c]*tx)*ty
    for i, (s, (y, h)) in enumerate(ROWS.items()):
        q = slice(y, y+h); r = np.arange(h)[:, None]+.5; e = np.minimum(r, h-r); m = .90+.13*soft(h, n, 4, 14, i)+.05*soft(h, n, 24, 128, i+20)+.03*(g.rand(h, n)-.5); z = np.full((h, n), .5)
        if s in ("steel", "girder", "plate"):                          # welded plates with rivets along the edges and seams
            seam = np.minimum(x % 256, 256-x % 256); m = m*(1-.22*(seam < 1.3)); z -= .3*(seam < 1.3); riv = ((np.abs(e-9) < 1.8) & (np.abs(x % 16-8) < 1.8)) | ((np.abs(seam-8) < 1.8) & (np.abs(r % 16-8) < 1.8)); z += .4*riv; m = m*(1+.09*riv)
        if s == "girder": st = np.abs(x % 64-32); m = m*(1+.10*(st < 3)-.14*((st >= 3) & (st < 6))); z += .3*(st < 3)
        if s == "rib": w = .5+.5*np.sin(2*pi*x/16); m = m*(.72+.34*w); z = .2+.6*w*np.ones((h, 1))
        if s == "cable": w = .5+.5*np.sin(2*pi*(x/16+r/12)); m = m*(.95+.06*w); z = .45+.1*w
        if s == "conc": seam = np.minimum(np.minimum(x % 128, 128-x % 128), np.minimum(r % 80, 80-r % 80)); m = m*(1-.12*(seam < 1.2)); z = z-.25*(seam < 1.2)
        if s != "conc": m = m*(1+.10*np.clip(1-e/5, 0, 1))              # edges catch the light
        warm = .035*soft(h, n, 3, 10, i+40)[..., None]*np.array((1, .35, -.5)); col[q][..., :3] = np.array(COL[s])*m[..., None]+warm; hgt[q] = z; rgh[q] = .85 if s == "conc" else .48
    maps(SHEET_K, np.clip(col, 0, 1), hgt, {"normal": .55}, rough=rgh)
    n = 512; g = np.random.RandomState(9); v = ((np.arange(n)+.5)/n*11.2)[:, None]; u = ((np.arange(n)+.5)/n)[None]; c = np.array((.155, .16, .17))*(.92+.16*soft(n, n, 24, 24, 3)+.10*(g.rand(n, n)-.5))[..., None]      # half a road: v = metres from the middle
    c *= (1-.10*np.exp(-((v % 5.4-1.5)/.5)**2)-.10*np.exp(-((v % 5.4-3.9)/.5)**2))[..., None]
    line = (np.abs(v-.22) < .09) | (np.abs(v-10.85) < .11) | ((np.abs(v-5.5) < .09) & (u < .5)); c = np.where(line[..., None], np.array((.83, .83, .80))*(.94+.1*g.rand(n, n))[..., None], c); px = np.ones((n, n, 4)); px[..., :3] = c      # middle line, edge line, dashes
    maps(SHEET_R, np.clip(px, 0, 1), .5+.1*g.rand(n, n), {"normal": .25}, rough=np.where(line, .6, .85)*np.ones((n, n)))

def bar(F, p, q, a, b=None, strip="steel", caps="", up=None): F.beam(V(*p), V(*q), [c*K for c in a], [c*K for c in b] if b else None, strip=strip, caps=caps, up=up)
def blk(F, x0, x1, y0, y1, z0, z1, strip, skip="", top=(1, 1)): box(F, V((x0+x1)/2, (y0+y1)/2, (z0+z1)/2), [(x1-x0)*K, (y1-y0)*K, (z1-z0)*K], strip, skip, top=top)
def tube(F, pts, r, n=8):
    pts = [V(*p) for p in pts]; r *= K; D = [(b-a).normalized() for a, b in zip(pts, pts[1:])]; D = [D[0]]+[(a+b).normalized() for a, b in zip(D, D[1:])]+[D[-1]]; R, L = [], 0
    for p, d in zip(pts, D): w = d.cross(X).normalized(); h = d.cross(w); R.append([p+(w*cos(2*pi*j/n)+h*sin(2*pi*j/n))*r for j in range(n)])
    for i, (A, B) in enumerate(zip(R, R[1:])):
        d = (pts[i+1]-pts[i]).length
        for j in range(n): m = (j+1) % n; F.add([A[j], A[m], B[m], B[j]], [S("cable", L+a*d, (j+b)/n) for a, b in ((0, 0), (0, 1), (1, 1), (1, 0))], (A[j]+A[m]+B[j]+B[m])/4-(pts[i]+pts[i+1])/2)
        L += d
def gem(F, x, y, z, r):                                                # small glowing ball, eight faces
    c = V(x, y, z); r *= K
    for a in (X, -X):
        for b in (Y, -Y):
            for d in (Z, -Z): F.add([c+a*r, c+b*r, c+d*r], [(0, 0)]*3, a+b+d)

leg = lambda z: 50-11*(z-6)/(TOP-6)                                     # the tower legs lean inwards: their middle at height z
cx = lambda z: 47-8*max(0, z-LOW)/(TOP-LOW)                             # the cables lean with them, from the towers out to the side truss
main = lambda j: LOW+(TOP-LOW)*((j-30)/15)**2
chord = lambda j: ROAD[j]+(0 if j in (15, 45) else CHORD)

def tower(F, j):
    y, r = Yj(j), ROAD[j]; blk(F, -62, 62, y-20, y+20, BED, 6, "conc", "b")
    for s in (1, -1):
        blk(F, *sorted((s*42, s*58)), y-14, y+14, 6, 9, "conc", "b", (.9, .94)); bar(F, (s*leg(8.5), y, 8.5), (s*leg(TOP+4), y, TOP+4), (10, 18), (7, 11), caps="")
        blk(F, *sorted((s*42, s*56)), y-13, y+13, r-9, r+2.5, "plate", "", (1, 1)); x = s*leg(TOP+5); blk(F, *sorted((x-4.5, x+4.5)), y-6.8, y+6.8, TOP+4, TOP+8, "plate")
    def cross(z, h, d, strip="steel"): bar(F, (-leg(z), y, z), (leg(z), y, z), (d, h), strip=strip)
    def ex(z0, z1, w=3.6):
        for s in (1, -1): bar(F, (-s*(leg(z0)-2), y+s*.6, z0), (s*(leg(z1)-2), y+s*.6, z1), (w, w), up=(0, 1, 0))
    cross(9.5, 3, 5); ex(10, r-9)                                        # below the road
    cross(r+53, 12, 6, "rib"); cross(TOP-3, 12, 6, "rib"); z = [r+59, r+59+(TOP-9-r-59)/3, r+59+(TOP-9-r-59)*2/3, TOP-9]
    for a in z[1:3]: cross(a, 4, 4.5)
    for a, b in zip(z, z[1:]): ex(a, b)
def pier(F, j):
    y, b = Yj(j), ROAD[j]-8; bar(F, (-42, y, b-1.5), (42, y, b-1.5), (7, 4), caps="01")
    for s in (1, -1): blk(F, *sorted((s*27, s*41)), y-7, y+7, BED, 2, "conc", "b", (.86, .86)); bar(F, (s*34, y, 1), (s*34, y, b-1), (4.5, 4.5)); bar(F, (-s*34, y+s*.4, 2.5), (s*34, y+s*.4, b-3), (2, 2), up=(0, 1, 0))

def half(tag, j0, j1, tw):
    F, R, G, N = Faces(), Faces(), Faces(), Faces(); end = 0 if j0 == 0 else 60; d = 1 if end == 0 else -1; J = range(j0, j1+1); span = [j for j in J if 15 <= j <= 45]
    for j in range(j0, j1):
        a, b, h, i = Yj(j), Yj(j+1), ROAD[j], ROAD[j+1]; u0, u1 = a*K, b*K
        def q(x0, z0, x1, z1, strip, n, w0=0, w1=1):
            F.add([V(x0, a, h+z0), V(x0, b, i+z0), V(x1, b, i+z1), V(x1, a, h+z1)], [S(strip, u0, w0), S(strip, u1, w0), S(strip, u1, w1), S(strip, u0, w1)], n)
        for s in (1, -1):
            q(s*40, 0, s*40, 3, "conc", (-s, 0, 0), .4, .6); q(s*40, 3, s*41.5, 3, "conc", Z, .6, .7); q(s*41.5, 3, s*41.5, 0, "conc", (s, 0, 0), .4, .6); q(s*41.5, 0, s*50, 0, "plate", Z); q(s*50, 0, s*50, -8, "girder", (s, 0, 0)); q(s*50, -8, 0, -8, "plate", -Z)      # barrier, side strip, girder, underside
            R.add([V(0, a, h), V(0, b, i), V(s*40, b, i), V(s*40, a, h)], [(j*2, 0), (j*2+2, 0), (j*2+2, 1), (j*2, 1)], Z)
            R.add([V(s*40, a, h), V(s*40, b, i), V(s*40, b, i-4), V(s*40, a, h-4)], [(j*2, .9), (j*2+2, .9), (j*2+2, .93), (j*2, .93)], (s, 0, 0)); R.add([V(0, a, h-4), V(0, b, i-4), V(s*40, b, i-4), V(s*40, a, h-4)], [(j*2, .7), (j*2+2, .7), (j*2+2, .93), (j*2, .93)], -Z)      # 4 studs thick, like the map's own road decks
        if 15 <= j < 45:                                               # side truss
            m, zm = (a+b)/2, (h+i)/2
            for s in (1, -1):
                x = s*47; bar(F, (x, a, chord(j)), (x, b, chord(j+1)), (2.6, 2.4))
                if j not in (15, 44): bar(F, (x, a, h), (x, m, (chord(j)+chord(j+1))/2), (1.8, 1.8)); bar(F, (x, m, (chord(j)+chord(j+1))/2), (x, b, i), (1.8, 1.8)); bar(F, (x, m, zm), (x, m, (chord(j)+chord(j+1))/2), (1.5, 1.5))
                else: bar(F, (x, m, zm), (x, m, zm+CHORD/2), (1.5, 1.5))
    for j in ([j0, j1]):
        y, h = Yj(j), ROAD[j]
        if j == end:                                                   # the closed end of the deck, over the abutment
            for s in (1, -1): F.add([V(s*40, y, h), V(s*40, y, h+3), V(s*41.5, y, h+3), V(s*41.5, y, h)], [S("conc", a, .4+.2*b) for a, b in Q4], (0, -d, 0))
            F.add([V(-50, y, h), V(50, y, h), V(50, y, h-8), V(-50, y, h-8)], [S("conc", a*28, .5+.2*b) for a, b in Q4], (0, -d, 0)); blk(F, -50, 50, *sorted((y, y+d*30)), BED, min(h, ROAD[j+d])-7.9, "conc", "bt")
    y0, e = Yj(end)+d*36, 1 if end == 0 else 59; za = ROAD[e]+5; T = [(s, [(s*cx(TOP-(TOP-za)*t/10), Yj(tw)+(y0-Yj(tw))*t/10, TOP-(TOP-za)*t/10) for t in range(11)]) for s in (1, -1)]; hp = lambda y: ROAD[end]+(ROAD[end+d]-ROAD[end])*min(1, abs(y-Yj(end))/PAN)
    for s, back in T:
        tube(F, [back[0], back[-1]], 2); blk(F, *sorted((s*42.2, s*53)), *sorted((y0-d*26, y0+d*8)), hp(y0-d*26)-6, hp(y0)+9, "conc", "", (.85, .8)); C = [(s*cx(main(j)), Yj(j), main(j)) for j in span]; tube(F, C, 2)      # straight back cable, its anchor block, main cable
        for j in span:
            if j not in (15, 45) and not (j == 30 and tag == "N"): bar(F, (s*47, Yj(j), ROAD[j]-.5), (s*47, Yj(j), chord(j)), (2, 2)); bar(F, (s*47, Yj(j), chord(j)), (s*cx(main(j)), Yj(j), main(j)), (1.5, 1.5))
        # lamps every second joint, joined for the check by 6 mm slivers hidden in the posts, truss, hangers and girders
        spine = []
        for j in J:
            on, yy = 15 < j < 45, Yj(j); p = (s*47, yy, chord(j)) if 15 <= j <= 45 else (s*44.5, yy, ROAD[j]-2); spine.append(p)
            if j % 2 == 0 and j not in (0, 30, 60) or (j == 30 and tag == "S"):
                z = ROAD[j]+CHORD+(0 if on else -1)
                if on: bar(F, (s*47, yy, z), (s*41.4, yy, z), (1.2, 1), caps="1")
                else: bar(F, (s*44.5, yy, ROAD[j]-.3), (s*44.5, yy, z+.5), (1.1, 1.1), (.8, .8), caps="1"); bar(F, (s*44.5, yy, z), (s*41.4, yy, z), (.9, 1), caps="1")
                blk(G, *sorted((s*41, s*44)), yy-1.6, yy+1.6, z-1.1, z-.45, "steel"); c = (s*43.4, yy, z-.6); mid = (s*(44.5 if not on else 46.8), yy, z-.1); G.wire(V(*c), V(*mid), V(*p))
        G.wire(*[V(*p) for p in spine]); k = 20 if tag == "S" else 40; G.wire(V(s*47, Yj(k), chord(k)), V(s*cx(main(k)), Yj(k), main(k)))
        for path in (back[::-1], C if tag == "S" else C[::-1]):
            for a, b in zip(path, path[1:]): G.wire(V(*a), V(*b))
        for p in back[1:-1]+[c for c in C if abs(c[1]) < 630 and not (tag == "N" and abs(c[1]) < 1)]: gem(G, p[0], p[1], p[2]+2.9, 1.5); G.wire(V(*p), V(p[0], p[1], p[2]+1.9))      # a bulb on top of the cable
        x = s*leg(TOP+5); gem(N, x, Yj(tw), TOP+9.2, 2.2); N.wire(V(x, Yj(tw), TOP+7.5), V(x, Yj(tw), TOP-3), V(0, Yj(tw), TOP-3))
    m = j0+4 if end == 0 else j1-4; G.wire(V(-44.5, Yj(m), ROAD[m]-2), V(-44.5, Yj(m), ROAD[m]-6), V(44.5, Yj(m), ROAD[m]-6), V(44.5, Yj(m), ROAD[m]-2))
    tower(F, tw); y, r = Yj(tw), ROAD[tw]; a, b = r+59, TOP-9; zs = [(r+47.5, 2.6), (a+(b-a)/3-2.4, 1.8), (a+(b-a)*2/3-2.4, 1.8), (TOP-8.5, 2.6)]      # light bars under the four beams of the tower, front and back
    G.wire(V(47, y, r), V(leg(zs[0][0]), y, zs[0][0]), V(leg(zs[-1][0]), y, zs[-1][0]))
    for z, o in zs:
        for e in (1, -1): x = leg(z)-2; blk(G, -x, x, y+e*o-.5, y+e*o+.5, z-.5, z+.5, "steel", "ew"); G.wire(V(leg(z), y, z), V(x-.5, y+e*o, z))
    for j in ((5, 10) if end == 0 else (50, 55)): pier(F, j)
    for n, f in (("Steel", F), ("Road", R), ("Lights", G), ("Beacons", N)): part("%s_%s" % (n, tag), [f.obj("%s_%s" % (n, tag))])

if __name__ == "__main__":
    sheets(); half("S", 0, 30, 15); half("N", 30, 60, 45)

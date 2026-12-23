# Phone_Booth: classic phone booth after Maaz's five pictures: glass on three sides, closed back with the pay phone on it, curved roof, a lit sign on every side. Door to -Y.
# One mesh; the colours are versions of the sheet. The emblem over the sign is a plain cherry blossom, not the royal crown of the pictures.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_KiriParking"))
import parking
from parking import *
import bmesh
SHEET_P, GLASS, HERE = "Phone_Booth.png", "Phone_Booth_Glass.png", os.path.dirname(os.path.abspath(__file__))
COLOURS = {"_Black": (.085, .087, .095), "_Brown": (.33, .175, .09), "": (.80, .045, .06)}      # "": the main sheet, red
W, WALL, HEAD, OW, Z0, Z1 = .48, 2.07, .455, .2975, .34, 1.905          # half width, top of the walls, half width of the head, half width of the glass, its bottom and top
PICS = {"front": (0, 0, 400, 828), "back": (404, 0, 400, 828), "head": (0, 832, 400, 152), "phone": (808, 0, 212, 300), "low": (808, 304, 212, 170)}; ROWS = {"paint": (480, 60), "in": (544, 60), "base": (608, 60), "black": (672, 60), "steel": (736, 60)}      # rows sit right of the pictures
def S(s, a, b): y, h = ROWS[s]; return ((812+(a*180) % 204)/1024, (y+3+min(max(b, 0), 1)*(h-6))/1024)
def pic(n, a, b): x, y, w, h = PICS[n]; return ((x+2+a*(w-4))/1024, (y+2+b*(h-4))/1024)
kit.S = parking.S = S; parking.pic = pic

def sheets():
    n = 1024; g = np.random.RandomState(3); paint, shade, hgt, rgh = np.ones((n, n)), np.ones((n, n)), np.full((n, n), .5), np.full((n, n), .38); own = np.zeros((n, n, 3))
    def area(name): x, y, w, h = PICS[name]; return (slice(y, y+h), slice(x, x+w)), *np.meshgrid((np.arange(w)+.5)/w, (np.arange(h)+.5)/h), w, h
    def frame(q, u, v, w, h, x0, y0, x1, y1, t=5):                      # raised moulding line along a rectangle
        d = np.minimum(np.minimum(u-x0, x1-u)*w, np.minimum(v-y0, y1-v)*h); k = np.clip(1-np.abs(d)/t, 0, 1); hgt[q] += .28*k; shade[q] *= 1+.10*k-.22*np.clip(1-np.abs(d-t-1)/2.5, 0, 1)
    ox, z = .5-OW/(2*W), lambda a: (a-.09)/(WALL-.09)
    q, *a = area("front"); frame(q, *a, .075, .03, .925, z(1.99)); frame(q, *a, ox-.03, z(Z0-.03), 1-ox+.03, z(Z1+.03), 4)
    q, *a = area("back"); frame(q, *a, .08, .03, .92, z(1.99)); frame(q, *a, .12, .05, .88, z(1.95), 3)
    q, u, v, w, h = area("head"); hz = lambda a: (a-WALL)/(2.45-WALL); frame(q, u, v, w, h, .5-.375/.91, hz(2.085), .5+.375/.91, hz(2.235), 4)
    x, y = (u-.5)*.91, WALL+v*(2.45-WALL)-2.318; r, t = np.hypot(x, y), np.arctan2(x, y); k = np.cos(2.5*t); edge = .019+.024*np.abs(k)**.7-.007*np.exp(-((np.abs(k)-1)/.03)**2); f = np.clip((edge-r)*420, 0, 1); f *= 1-.8*(r < .008); hgt[q] += .4*f; shade[q] *= 1+.14*f-.25*np.clip(1-np.abs(r-edge-.003)/.004, 0, 1)      # cherry blossom
    q, u, v, w, h = area("phone"); C = np.ones((h, w, 3))*(.05, .05, .055); H = np.full((h, w), .5); paint[q] = 0      # pay phone: coin slots, dial on a white plate
    for i in range(4): m = np.hypot((u-(.2+.2*i))*w, (v-.9)*h) < 11; C[m] = (.62, .63, .65); H[m] = .8; C[m & (np.abs(u-(.2+.2*i))*w < 1.6)] = (.05, .05, .05)
    m = (np.abs(u-.5) < .36) & (v > .24) & (v < .8); C[m] = (.86, .86, .83); H[m] = .6; r = np.hypot((u-.5)*w, (v-.52)*h); C[r < 66] = (.07, .07, .075); H[r < 66] = .75; C[r < 24] = (.82, .82, .79)
    for i in range(10): m = np.hypot((u-.5)*w-45*cos(.9+i*.55), (v-.52)*h-45*sin(.9+i*.55)) < 9; C[m] = (.86, .86, .83); H[m] = .5
    m = (np.abs(u-.5) < .3) & (np.abs(v-.12) < .035); C[m] = (.62, .63, .65); own[q] = C; hgt[q] = H; rgh[q] = .3
    q, u, v, w, h = area("low"); C = np.ones((h, w, 3))*(.05, .05, .055); paint[q] = 0; C[(u > .52) & (u < .9) & (v > .14) & (v < .86)] = (.86, .86, .83); C[(u > .1) & (u < .42) & (v > .2) & (v < .6)] = (.02, .02, .02); own[q] = C; rgh[q] = .3      # white card and the coin return
    for s, (y, h) in ROWS.items():
        q = (slice(y, y+h), slice(808, 1024)); e = np.arange(h)+.5; e = np.minimum(e, h-e)[:, None]; shade[q] *= 1+.12*np.clip(1-e/4, 0, 1)
        if s == "in": shade[q] *= .86
        if s in ("base", "black", "steel"): paint[q] = 0; own[q] = {"base": (.06, .06, .062), "black": (.05, .05, .055), "steel": (.62, .63, .65)}[s]
    i = np.linspace(0, 14.99, n); a = i.astype(int); f = i-a; so = g.rand(16, 16); so = (so[a][:, a]*(1-f)+so[a][:, a+1]*f)*(1-f)[:, None]+(so[a+1][:, a]*(1-f)+so[a+1][:, a+1]*f)*f[:, None]; shade *= .95+.09*so
    for tag, c in COLOURS.items():
        px = np.ones((n, n, 4)); px[..., :3] = np.clip((np.array(c)*paint[..., None]+own*(1-paint[..., None]))*shade[..., None], 0, 1)
        if tag: write_png(os.path.join(TEX, SHEET_P.replace(".png", tag+".png")), px)
        else: maps(SHEET_P, px, np.clip(hgt, 0, 1), {"normal": .8}, rough=rgh)
    im = bpy.data.images.load(os.path.join(HERE, "lettering.png")); im.colorspace_settings.name = 'Non-Color'; L = np.array(im.pixels[:]).reshape(im.size[1], im.size[0], -1)[..., 0]; bpy.data.images.remove(im)      # glass above, sign letters below; bottom row clear
    G = np.zeros((512, 512, 4)); G[..., :3] = (.05, .05, .055); yy, xx = (np.arange(144)*L.shape[0]/144).astype(int), (np.arange(512)*L.shape[1]/512).astype(int); fine = sum(L[np.clip(yy+i, 0, L.shape[0]-1)][:, np.clip(xx+j, 0, L.shape[1]-1)] for i in (-1, 0, 1) for j in (-1, 0, 1))/9; G[8:152, :, 3] = fine
    u, v = np.meshgrid(np.arange(512)/512, np.arange(352)/352); s = np.clip(1-np.abs((u+v*.9-.75))/.10, 0, 1)*.5+np.clip(1-np.abs((u+v*.9-1.05))/.04, 0, 1)*.4; s = s**.6; G[160:, :, :3] = (.86, .93, .95); G[160:, :, 3] = .04+.07*s      # clear glass: only a hint of shine, so the phone shows
    maps(GLASS, np.clip(G, 0, 1), None, {"rough": .12})
GP = lambda a, b: (.01+.98*a, (164+344*b)/512); GL = lambda a, b: (a, (8+144*b)/512); CLEAR = (.5, 2/512)

def rot(k): return lambda x, y, z: Matrix.Rotation(k*pi/2, 3, 'Z')@Vector((x, y, z))      # side k: 0 door (-Y), 1 +X, 2 back, 3 -X
top = lambda x, y: 2.5-.055*((x/W)**2+(y/W)**2)-.05*(x*y/W/W)**2        # the curved roof

if __name__ == "__main__":
    sheets(); B, T, G = Faces(), Faces(), Faces(); C = .02; zz = lambda z: (z-.09)/(WALL-.09)
    for k in range(4):
        R = rot(k); n, up, side = R(0, -1, 0), Z, R(1, 0, 0)
        def wall(F, p, uv, nn=n): F.add([R(*q) for q in p], uv, nn)
        def fq(x0, z0, x1, z1, y=-W, name="front"): wall(B, [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], [pic(name, .5+a/(2*W), zz(b)) for a, b in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))])
        e = W-C; B.add([R(e, -W, .09), R(W, -e, .09), R(W, -e, WALL), R(e, -W, WALL)], [S("paint", b, a) for a, b in ((.2, 0), (.8, 0), (.8, 1.1), (.2, 1.1))], R(1, -1, 0))      # soft corner
        if k == 2: fq(-e, .09, e, WALL, name="back"); wall(B, [(-.43, -.43, .1), (.43, -.43, .1), (.43, -.43, WALL), (-.43, -.43, WALL)], [S("in", a, b) for a, b in Q4], -n)
        else:
            fq(-e, .09, e, Z0); fq(-e, Z1, e, WALL); fq(-e, Z0, -OW, Z1); fq(OW, Z0, e, Z1); y0, y1 = -W, -.43
            for a, b, nn in (((-OW, Z0), (OW, Z0), Z), ((-OW, Z1), (OW, Z1), -Z), ((-OW, Z0), (-OW, Z1), side), ((OW, Z0), (OW, Z1), -side)): wall(B, [(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])], [S("paint", c, d) for c, d in Q4], nn)
            for x0, z0, x1, z1 in ((-.43, .1, .43, Z0), (-.43, Z1, .43, WALL), (-.43, Z0, -OW, Z1), (OW, Z0, .43, Z1)): wall(B, [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], [S("in", a, b) for a, b in Q4], -n)
            for x in (-.2, .2): B.beam(R(x, -.462, Z0), R(x, -.462, Z1), (.022, .026) if k % 2 == 0 else (.026, .022), strip="paint", caps="")
            for i in range(1, 6): z = Z0+(Z1-Z0)*i/6; B.beam(R(-OW, -.462, z), R(OW, -.462, z), (.026, .022), strip="paint", caps="", up=Z)
            T.add([R(-.455, -.455, Z0-.02), R(.455, -.455, Z0-.02), R(.455, -.455, Z1+.02), R(-.455, -.455, Z1+.02)], [GP(a, b) for a, b in Q4], n)
        # head with the lit sign, ledge under it, rim of the roof
        N = 6; X_ = [-HEAD+2*HEAD*i/N for i in range(N+1)]; hp = [(-HEAD, WALL), (HEAD, WALL)]+[(x, top(x, W)-.05) for x in X_[::-1]]; wall(B, [(x, -HEAD, z) for x, z in hp], [pic("head", .5+x/(2*HEAD), (z-WALL)/(2.45-WALL)) for x, z in hp])
        wall(B, [(-e, -W, WALL), (e, -W, WALL), (HEAD, -HEAD, WALL), (-HEAD, -HEAD, WALL)], [S("paint", a, .3+.4*b) for a, b in Q4], Z)
        sg = [(-.345, 2.105), (.345, 2.105), (.345, 2.215), (-.345, 2.215)]; wall(G, [(x, -HEAD-.004, z) for x, z in sg], [(0, 0)]*4); wall(T, [(x, -HEAD-.008, z) for x, z in sg], [GL(a, b) for a, b in Q4])
        G.wire(R(-.345, -HEAD-.004, 2.105), Vector((-.1, -.1, 2.055))); c = R(-.345, -HEAD-.008, 2.105); i = len(T.uv); T.wire(c, R(-.40, -.44, 2.08), R(-.455, -.455, 1.88)); T.uv[i:] = [CLEAR]*(len(T.uv)-i)
        for a, b in zip([-W+2*W*i/N for i in range(N)], [-W+2*W*(i+1)/N for i in range(N)]):
            h0, h1 = top(a, W), top(b, W); wall(B, [(a, -W, h0-.05), (b, -W, h1-.05), (b, -W, h1), (a, -W, h0)], [S("paint", c, d) for c, d in ((a, 0), (b, 0), (b, 1), (a, 1))]); wall(B, [(a, -W, h0-.05), (b, -W, h1-.05), (b*HEAD/W, -HEAD, h1-.05), (a*HEAD/W, -HEAD, h0-.05)], [S("paint", c, d) for c, d in ((a, .2), (b, .2), (b, .5), (a, .5))], -Z)
    g = [-W+2*W*i/6 for i in range(7)]
    for a, b in zip(g, g[1:]):
        for c, d in zip(g, g[1:]): B.add([(x, y, top(x, y)) for x, y in ((a, c), (b, c), (b, d), (a, d))], [S("paint", .2+(x+W)*.5, .15+.7*(y+W)/(2*W)) for x, y in ((a, c), (b, c), (b, d), (a, d))], Z)
    box(B, (0, 0, .045), (1.0, 1.0, .09), "base", "b", top=(.985, .985)); B.add([(-.43, -.43, .1), (.43, -.43, .1), (.43, .43, .1), (-.43, .43, .1)], [S("base", a, b) for a, b in Q4], Z); B.add([(-.43, -.43, WALL-.005), (.43, -.43, WALL-.005), (.43, .43, WALL-.005), (-.43, .43, WALL-.005)], [S("in", a, b) for a, b in Q4], -Z)
    box(G, (0, 0, 2.06), (.34, .34, .03), "steel", "t"); G.wire(Vector((-.17, -.17, 2.045)), Vector((-.1, -.1, 2.055)))      # ceiling lamp
    # pay phone on the back wall: upper body with the dial, lower box, handset on its left, cord
    box(B, (.02, .365, 1.45), (.21, .13, .30), "black", "n", face={"s": "phone"}); box(B, (.02, .355, 1.215), (.21, .15, .17), "black", "n", face={"s": "low"})
    B.beam((-.125, .33, 1.36), (-.125, .33, 1.56), (.034, .04), strip="black", caps=""); box(B, (-.125, .325, 1.345), (.06, .075, .055), "black"); box(B, (-.125, .325, 1.575), (.06, .075, .055), "black"); B.beam((-.13, .37, 1.50), (-.08, .37, 1.50), (.03, .03), strip="steel", caps="")
    P_ = [(-.125, .33, 1.33), (-.155, .335, 1.15), (-.13, .34, 1.03), (-.085, .35, 1.02), (-.05, .36, 1.14)]
    for a, b in zip(P_, P_[1:]): B.beam(a, b, (.012, .012), strip="steel", caps="")
    o = B.obj("Body"); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bm.to_mesh(o.data); bm.free(); part("Body", [o]);      # joined corners: the roof shades smooth
    part("Glass", [T.obj("Glass")]); part("Light", [G.obj("Light")]); print("BUILT", sum(len(f)-2 for f in B.f), sum(len(f)-2 for f in T.f), sum(len(f)-2 for f in G.f))

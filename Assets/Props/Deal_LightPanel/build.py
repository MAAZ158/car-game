# Bronze wall panel lit from behind. One part: a flat sheet set back in a slim frame. The holes are painted: colour, normal, roughness and metal maps, and Deal_LightPanel_Emissive.png (white = glows).
# The factory does not know glow masks, so this script puts the file into Build/ itself; the final build copies everything from there into Export/.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Deal"))
from deal import *
H = SIZE[2]; W, B, FR, IN = 1.60, .06, .055, .030                       # half width, half depth, frame width, how far the sheet sits behind the frame
PW, PH, NP = 2*(W-FR), 2.395, 960                                     # the pattern: as wide as the sheet, repeats every 2.395 m upwards (V1: exactly twice); px across, the last 64 px are plain bronze for the frame
def pattern():
    r = np.random.RandomState(12); n = 1024; sx, sy = PW/NP, PH/n; done = []; bare = soft(256, 256, 9, 7, 18)      # bare: a few quieter patches
    for rad, tries in ((.088, 26), (.070, 60), (.055, 260), (.043, 900), (.033, 2600), (.024, 5200), (.016, 6000)):
        for _ in range(tries):
            q = rad*r.uniform(.85, 1.15); x, y = r.uniform(q+.012, PW-q-.012), r.uniform(0, PH)
            if r.rand() < np.clip((bare[int(y/PH*256) % 256, int(x/PW*256) % 256]-.66)*4, 0, .85): continue
            if done: d = np.array(done); dy = np.abs(d[:, 1]-y); dy = np.minimum(dy, PH-dy); ok = (np.hypot(d[:, 0]-x, dy) > (d[:, 2]+q)*1.04+.013).all()
            if not done or ok: done.append((x, y, q))
    hole, deep = np.zeros((n, n)), np.zeros((n, n))                      # hole: 1 inside; deep: 0 at the edge .. 1 in the middle
    for x, y, q in done:
        a, e, p2, p3 = r.uniform(0, pi), r.uniform(.72, 1), r.uniform(0, 6), r.uniform(0, 6); k = int(q*1.3/min(sx, sy))+3; cx, cy = int(x/sx), int(y/sy); iy, ix = np.arange(cy-k, cy+k+1), np.arange(max(0, cx-k), min(NP, cx+k+1))
        dx, dy = np.meshgrid((ix+.5)*sx-x, (iy+.5)*sy-y); u, v = dx*cos(a)+dy*sin(a), (dy*cos(a)-dx*sin(a))/e; t = np.arctan2(v, u); g = np.hypot(u, v)/(q*(1+.07*np.cos(2*t+p2)+.05*np.cos(3*t+p3)))
        w = np.ix_(iy % n, ix); hole[w] = np.maximum(hole[w], np.clip((1-g)*q/.0045+.5, 0, 1)); deep[w] = np.maximum(deep[w], np.clip((1-g)*q/.022, 0, 1))
    print("BUILT pattern,", len(done), "holes, %.0f %% open" % (100*hole[:, :NP].mean())); m = hole[..., None]
    up = np.clip(hole-np.roll(np.roll(hole, 3, 0), -2, 1), 0, 1)[..., None]    # the thickness of the sheet, seen at one side of every hole
    br = np.array((.40, .295, .175))*(.90+.14*soft(n, n, 6, 5, 3)+.08*np.random.RandomState(4).rand(n, n))[..., None]; br[:, NP:] = np.array((.62, .465, .275))*(.92+.12*np.random.RandomState(5).rand(1, n-NP, 1))
    lit = np.array((1, .74, .44))+(np.array((1, .87, .64))-np.array((1, .74, .44)))*deep[..., None]; c = br*(1-m)+lit*m; c = c*(1-.55*up)+np.array((.50, .34, .17))*.55*up
    maps("Deal_LightPanel.png", np.dstack([c, np.ones((n, n))]), .75-.5*hole, {"normal": .6}, rough=.38+.25*hole, metal=.6*(1-hole)); mask = hole*(.62+.38*deep)*(1-.6*up[..., 0])
    for d in (TEX, os.path.join(ROOT, "Build")): os.makedirs(d, exist_ok=True); write_png(os.path.join(d, "Deal_LightPanel_Emissive.png"), mask[..., None])
if VARIANT == 1: pattern()
F = Faces(); f = lambda a, b: ((NP+8+min(max(b, 0), 1)*48)/1024, a/PH)      # plain bronze: a in metres along the piece, b across it
U = NP/1024; x0, z0, z1 = W-FR, FR, H-FR; y = -B+IN; v0 = 0 if VARIANT == 1 else .23
F.add([(-x0, y, z0), (x0, y, z0), (x0, y, z1), (-x0, y, z1)], [(.5/1024, v0), (U-.5/1024, v0), (U-.5/1024, v0+(z1-z0)/PH), (.5/1024, v0+(z1-z0)/PH)], -Y)
O, I = [(-W, 0), (W, 0), (W, H), (-W, H)], [(-x0, z0), (x0, z0), (x0, z1), (-x0, z1)]
for k in range(4):
    a, b, c, d = O[k], O[(k+1) % 4], I[(k+1) % 4], I[k]; L = abs(b[0]-a[0])+abs(b[1]-a[1]); n = X*((k == 1)-(k == 3))+Z*((k == 2)-(k == 0)); p = lambda q, yy: (q[0], yy, q[1])
    F.add([p(a, -B), p(b, -B), p(c, -B), p(d, -B)], [f(0, 0), f(L, 0), f(L-FR, 1), f(FR, 1)], -Y)      # frame, its inner edge, its outside
    F.add([p(d, -B), p(c, -B), p(c, y), p(d, y)], [f(0, 0), f(L, 0), f(L, .5), f(0, .5)], -n); F.add([p(a, -B), p(b, -B), p(b, B), p(a, B)], [f(0, 0), f(L, 0), f(L, 1), f(0, 1)], n)
F.add([p(q, B) for q in O], [f(0, 0), f(0, 1), f(H, 1), f(H, 0)], Y)
weld("Panel", F)

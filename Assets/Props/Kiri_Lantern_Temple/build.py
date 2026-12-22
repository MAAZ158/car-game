# Kiri_Lantern_Temple: V1 huge red paper lantern with black caps and gold bands, V2 gold lantern, as in Maaz's night photo. Mark: a see-through skin 8 mm in front of the glow:
# V1 paper ribs and a black panel with a gold frame and a cherry blossom (no lettering), V2 a gold lattice.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_KiriLamps"))
from kit import *
sheet(); B, O, G, M = Faces(), Faces(), Faces(), Faces()                # Body, Gold, Light, Mark
R, RC, H, C, N = ((.75, .50, 1.9, .16, 16), (.47, .33, 1.5, .13, 12))[VARIANT-1]; HOOK = .16; z0, z1 = C, H-HOOK-C
def skin(u, v):
    """top half V1, bottom half V2; u once round (front .75, back .25), v up the lantern"""
    px = np.zeros(u.shape+(5,)); w = (v*2) % 1; one = v >= .5; px[..., 4] = .5; gold = np.array((.90, .66, .22)); dark = np.array((.05, .04, .035))
    rib = np.abs((w*15) % 1-.5) < .06; px[..., :3] = np.where(rib[..., None], np.array((.35, .03, .02)), px[..., :3]); a = np.where(rib, .55, 0)
    for c in (.25, .75):                                               # panel 1.1 m wide, 1.05 m tall
        x, y = (u-c)*4.71, (w-.5)*1.42; ax, ay = np.abs(x)/.42, np.abs(y)/.50; e = np.maximum(ax, ay); inn = e < 1; fr = inn & (e > .90); q, th = np.hypot(x, y)/.31, np.arctan2(y, x)-pi/2; c5 = np.cos(2.5*th)**2; leaf = inn & (q < .62+.38*c5**.5-.16*np.clip((c5-.9)*10, 0, 1)) & (c5 > .03) & ((q > .22) | (q < .12))
        px[..., :3] = np.where(inn[..., None], np.where((fr | leaf)[..., None], gold, dark), px[..., :3]); a = np.where(inn, 1, a)
    s, t = (u*24) % 1, w*8                                             # gold lattice: uprights, rings and a row of small arches at both ends
    bars = (np.abs(s-.5) > .36) | (np.abs(t % 1-.5) > .43) | ((t > 3.3) & (t < 4.7) & (np.abs((u*12) % 1-.5)*2+np.abs(t-4)/.7 > .95)); shade = .72+.28*np.cos((s-.5)*pi)
    for i in range(3): px[..., i] = np.where(one, px[..., i], gold[i]*shade)
    px[..., 3] = np.where(one, a, bars); return px
texture("Kiri_Lantern_Temple_Mark.png", 1024, skin)
zm, h = (z0+z1)/2, (z1-z0)/2+.01; TT = (-1, -.90, -.62, -.25, .25, .62, .90, 1); prof = [(RC-.004+(R-.014-RC)*(1-abs(t)**(3.2 if VARIANT == 1 else 2.4))**.5, zm+h*t) for t in TT]
G.rev(prof, N); M.rev([(r+.008, z) for r, z in prof[1:-1]], N, uv=lambda a, z: (a, (.5 if VARIANT == 1 else 0)+.002+.496*(z-z0)/(z1-z0)))
F = B; st = "black"
F.rev([(RC-.10, 0), (RC, .03), (RC+.012, C)], N, cap0=True, strip=st); F.rev([(RC+.012, z1), (RC, z1+C-.04), (RC*.45, z1+C)], N, cap1=True, strip=st)
for z in (C-.035, z1-.015): O.rev([(RC+.034, z), (RC+.034, z+.04), (RC+.008, z+.055)], N); O.wire((RC+.034, 0, z), (0, 0, z))
O.wire((0, 0, C-.035), (0, 0, H)); F.wire((0, 0, 0), (0, 0, z1+C))      # hidden inside: top and bottom are one piece
F.wire((RC, 0, .03), (0, 0, .03)); F.wire((RC, 0, z1+C-.04), (0, 0, z1+C-.04))
O.beam((0, 0, z1+C-.02), (0, 0, H), (.07, .07), strip=st); O.rev([(.13, z1+C-.005), (.05, z1+C+.05)], 8, cap1=True); O.wire((.13, 0, z1+C-.005), (0, 0, z1+C-.005))
for k in range(4): a = pi/4+k*pi/2; O.beam((RC*.8*cos(a), RC*.8*sin(a), z1+C-.055), (0, 0, z1+C+.06), (.03, .03), caps="0")
def weld(F, name): o = F.obj(name); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bm.to_mesh(o.data); bm.free(); part(name, [o])
for F, name in ((B, "Body"), (O, "Gold"), (G, "Light"), (M, "Mark")): weld(F, name)

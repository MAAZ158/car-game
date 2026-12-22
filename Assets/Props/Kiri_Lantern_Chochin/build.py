# Kiri_Lantern_Chochin: round paper lantern with black rims and a wire handle. V1 tall, V2 large and round. Mark: a see-through skin 8 mm in front of the paper with
# thin rib lines and simple pictures (sun and leaf / waves), no lettering. The paper is plain neon: recolour the part for cream, white or red.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_KiriLamps"))
from kit import *
sheet(); B, G = Faces(), Faces()                                       # Body, Light
from lib import _picture
R, RC, H, C = ((.25, .135, .95, .07), (.4, .21, 1.15, .08))[VARIANT-1]; z0, z1 = C-.01, H-.14-C                          # radius, rim radius, height with handle, rim height
def skin(u, v):
    """top half V1, bottom half V2; u once round (front .75, back .25), v up the lantern"""
    px = np.zeros(u.shape+(5,)); px[..., :3] = .05; w = (v*2) % 1; one = v >= .5; a = np.where(np.abs((w*18) % 1-.5) < .07, .3, 0); px[..., :3] = np.where((a > 0)[..., None], np.array((.3, .17, .08)), px[..., :3])
    a = np.maximum(a, np.where(np.abs((u*6) % 1-.5) < .012, .22, 0)); ink = np.zeros(u.shape)
    for c in (.25, .75):
        gx = (u-c)
        for k, y in ((2, .68), (3, .32)): m = _picture(k, gx*1.571/.16, (w-y)*.67/.16)*(np.abs(gx) < .12)*(np.abs(w-y) < .25); ink = np.maximum(ink, m*one)
        m = _picture(1, gx*2.513/.25, (w-.5)*.86/.25)*(np.abs(gx) < .2); ink = np.maximum(ink, m*~one)
    px[..., :3] = np.where(ink[..., None] > 0, .035, px[..., :3]); px[..., 3] = np.maximum(a, ink); px[..., 4] = .5; return px
texture("Kiri_Lantern_Mark.png", 512, skin); M = Faces()
zm, h = (z0+z1)/2, (z1-z0)/2; T = (-1, -.86, -.55, .55, .86, 1); prof = [(RC-.002+(R-RC+.002)*(1-abs(t)**5)**.5, zm+h*t) for t in T]
G.rev(prof, 12); M.rev([(r+.008, z) for r, z in prof[1:5]], 12, uv=lambda a, z: (a, (.5 if VARIANT == 1 else 0)+.002+.496*(z-z0)/(z1-z0)))
B.rev([(RC, 0), (RC, C)], 12, cap0=True); B.rev([(RC, z1-.01), (RC, z1+C-.01)], 12, cap1=True)
wire = [(-RC, 0, z1+.01)]+[(RC*cos(a)*-1, 0, z1+C-.02+(H-z1-C+.013)*sin(a)) for a in (pi*i/5 for i in range(1, 5))]+[(RC, 0, z1+.01)]
B.path(wire, .014, .014, "black", "")
finish(B, G, ("Mark", M))

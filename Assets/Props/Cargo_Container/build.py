# Cargo_Container: 20-foot dock container, the size of those on Cargo_Ship. Doors to -Y. One mesh; the colours are versions of the sheet.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_KiriParking"))
import parking
from parking import *
import bmesh
SHEET_B, W, L, H = "Cargo_Container_Sheet.png", 2.44, 6.06, 2.59
COLOURS = {"_Blue": (.06, .22, .55), "_Yellow": (.90, .62, .07), "_Green": (.07, .40, .17), "": (.62, .09, .07)}      # "": the main sheet, red
PICS = {"side": (0, 0, 1024, 400), "door": (0, 404, 400, 430), "end": (404, 404, 400, 430)}; ROWS = {"frame": (840, 60), "steel": (904, 50), "dark": (958, 50)}
def S(s, a, b): y, h = ROWS[s]; return (a/3, (y+2+min(max(b, 0), 1)*(h-4))/1024)
def pic(n, a, b): x, y, w, h = PICS[n]; return ((x+2+a*(w-4))/1024, (y+2+b*(h-4))/1024)
kit.S = parking.S = S; parking.pic = pic

def sheets():
    n = 1024; g = np.random.RandomState(6); paint, shade, hgt, rgh = np.ones((n, n)), np.ones((n, n)), np.full((n, n), .5), np.full((n, n), .5)      # paint: 1 = container colour, 0 = grey steel
    def ribs(w, k): p = np.abs(((np.arange(w)+.5)/w*k) % 1-.5)*2; return np.clip((p-.28)/.3, 0, 1)      # flat-topped corrugation
    for name, k in (("side", 22), ("end", 9), ("door", 0)):
        x, y, w, h = PICS[name]; q = (slice(y, y+h), slice(x, x+w)); u, v = np.meshgrid((np.arange(w)+.5)/w, (np.arange(h)+.5)/h); e = np.minimum(np.minimum(u, 1-u)*w, np.minimum(v, 1-v)*h); ao = .82+.18*np.clip(e/16, 0, 1); low = .9+.1*np.clip(v*5, 0, 1)
        if k: r = ribs(w, k)[None]; shade[q] = (.84+.16*r)*ao*low; hgt[q] = .25+.5*r
        else:
            s = np.ones((h, w)); z = np.full((h, w), .5); s[np.abs(u-.5) < .006] = .3; z[np.abs(u-.5) < .006] = 0      # two door leaves with pressed panels
            for lf in (0, .5):
                for i in range(4): d = np.minimum(np.minimum(u-lf-.05, lf+.45-u)*w, np.minimum(v-(.05+i*.232), .05+i*.232+.2-v)*h); z = np.where(d > 0, .5-.3*np.clip(d/7, 0, 1), z); s = np.where((d > 0) & (d < 7), .84, s)
            shade[q] = s*ao*low; hgt[q] = z
            for i in range(4):
                for lf in (.012, .962): m = (u > lf) & (u < lf+.026) & (np.abs(v-(.12+i*.25)) < .02); paint[q] = np.where(m, .25, paint[q]); hgt[q] = np.where(m, .9, hgt[q])      # hinges
    for s, (y, h) in ROWS.items(): v = ((np.arange(h)+.5)/h)[:, None]; q = slice(y, y+h); shade[q] = 1.02+.14*np.clip(1-np.minimum(v, 1-v)*h/4, 0, 1); paint[q] = s == "frame"; shade[q] *= .16 if s == "dark" else 1
    soft = g.rand(18, 18); i = np.linspace(0, 16.99, n); a = i.astype(int); f = i-a; soft = (soft[a][:, a]*(1-f)+soft[a][:, a+1]*f)*(1-f)[:, None]+(soft[a+1][:, a]*(1-f)+soft[a+1][:, a+1]*f)*f[:, None]; shade *= .95+.09*soft+.03*(g.rand(n, n)-.5)
    grey = np.array((.50, .51, .52))
    for tag, c in COLOURS.items():
        px = np.ones((n, n, 4)); px[..., :3] = np.clip((np.array(c)*paint[..., None]+grey*(1-paint[..., None]))*shade[..., None], 0, 1)
        if tag: write_png(os.path.join(TEX, SHEET_B.replace(".png", tag+".png")), px)
        else: maps(SHEET_B, px, hgt, {"normal": 1.0}, rough=rgh)

if __name__ == "__main__":
    sheets(); B = Faces(); w, l, p, r = W/2, L/2, .11, .035                # p: thickness of the frame, r: how far the walls lie behind it
    for sx in (1, -1):
        x = sx*(w-r); B.add([(x, -l+p, .15), (x, l-p, .15), (x, l-p, H-p), (x, -l+p, H-p)], [pic("side", a, b) for a, b in Q4], (sx, 0, 0))
    B.add([(-w+p, l-r, .15), (w-p, l-r, .15), (w-p, l-r, H-p), (-w+p, l-r, H-p)], [pic("end", a, b) for a, b in Q4], Y); y = -l+r; B.add([(-w+p, y, .15), (w-p, y, .15), (w-p, y, H-p), (-w+p, y, H-p)], [pic("door", a, b) for a, b in Q4], -Y)
    z = H-.025; B.add([(-w+p, -l+p, z), (-w+p, l-p, z), (w-p, l-p, z), (w-p, -l+p, z)], [pic("side", a, b) for a, b in Q4], Z); z = .06; B.add([(-w+p, -l+p, z), (-w+p, l-p, z), (w-p, l-p, z), (w-p, -l+p, z)], [S("dark", a*L, b) for a, b in Q4], -Z)
    for sx in (1, -1):
        for sy in (1, -1):
            c = (sx*(w-p/2), sy*(l-p/2)); B.beam((*c, .1), (*c, H-.1), (p, p), strip="frame", caps="")
            for zz in (.06, H-.06): box(B, (sx*(w-.085), sy*(l-.09), zz), (.17, .18, .12), "steel")      # corner castings, flush with the outside
        B.beam((sx*(w-p/2), -l+.17, .087), (sx*(w-p/2), l-.17, .087), (p-.01, .135), strip="frame", caps=""); B.beam((sx*(w-p/2), -l+.17, H-p/2), (sx*(w-p/2), l-.17, H-p/2), (p-.01, p-.01), strip="frame", caps="")
        for yy in (-1.05, 1.05): x = sx*(w-.002); B.add([(x, yy-.18, .04), (x, yy+.18, .04), (x, yy+.18, .135), (x, yy-.18, .135)], [S("dark", a*.3, b) for a, b in Q4], (sx, 0, 0))      # forklift pockets
    for sy in (1, -1):
        B.beam((-w+.16, sy*(l-p/2), .087), (w-.16, sy*(l-p/2), .087), (p-.01, .135), strip="frame", caps=""); B.beam((-w+.16, sy*(l-p/2), H-p/2), (w-.16, sy*(l-p/2), H-p/2), (p-.01, p-.01), strip="frame", caps="")
    y = -l+.012                                                          # locking bars and handles
    for x in (-.82, -.32, .32, .82):
        B.beam((x, y, .13), (x, y, H-.10), (.04, .04), strip="steel", caps="")
        for zz in (.32, 1.3, 2.25): box(B, (x, y+.012, zz), (.10, .035, .07), "steel", skip="n")
        s = 1 if x in (-.82, .32) else -1; B.beam((x, y-.004, 1.02), (x+s*.36, y-.004, 1.02), (.035, .045), strip="steel", caps="1", up=Z)
    o = B.obj("Body"); part("Body", [o]); v = np.array(B.v); print("BUILT", v.min(0).round(3), v.max(0).round(3), sum(len(f)-2 for f in B.f))

# Shared by Kiri_ParkingWall, Kiri_ParkingMachine, Kiri_ParkingSign, Kiri_ParkingLamp and Kiri_WheelStop: one 1024 px sheet (byte-identical for each) on top of the lamp kit's Faces helpers.
# After Maaz's coin-parking photos. Everything is drawn here; no photo is used. The machine's labels are plain marks, no words, no brand.
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_KiriLamps"))
import kit
from kit import *
SHEET = "Kiri_Parking_Sheet.png"; N = 1024; WIDE = 4.48                # metres across the sheet = one 16 stud wall section
BURY = .12                                                             # machine, sign and lamp: this much of the foot goes into the sloping ground
ROW = {"block": (0, 366), "cap": (370, 50), "conc": (424, 64), "galv": (492, 64), "yellow": (560, 64), "dark": (628, 32), "white": (664, 32)}      # first pixel row from the bottom, height
PIC = {"front": (0, 256), "blue": (260, 256), "plate": (520, 256), "roof": (780, 240)}; PY, PH = 704, 320      # first column, width
def parking_sheet():
    col, hgt, rgh, met = np.ones((N, N, 4)), np.full((N, N), .5), np.full((N, N), .6), np.zeros((N, N)); g = np.random.RandomState(4)
    def soft(h, w, seed, a=6, b=2, n=10): r = np.random.RandomState(seed); u, y = np.meshgrid(np.arange(w)/w, np.arange(h)/h); s = sum(np.sin(2*pi*(r.randint(1, a+1)*u+r.uniform(-b, b)*y)+r.uniform(0, 6))/(1+i*.25) for i in range(n)); return (s-s.min())/np.ptp(s)
    def view(y, h, x=0, w=N): q = (slice(y, y+h), slice(x, x+w)); return col[q][..., :3], hgt[q], rgh[q], met[q]
    def plain(name, c, rough, metal=0, amt=.10, grain=.03):
        y, h = ROW[name]; C, H, R, M = view(y, h); C[:] = np.array(c)*(1-amt/2+amt*soft(h, N, y+1, 7, 1.5)+grain*(g.rand(h, N)-.5)*2)[..., None]; R[:] = rough; M[:] = metal; return C, H, R, M
    # block wall: 11 blocks by 8 rows (0.41 x 0.20 m); the two lowest rows are in the ground
    C, H, R, M = plain("block", (.56, .545, .51), .92, amt=.16, grain=.055); h = ROW["block"][1]; x, y = np.meshgrid(np.arange(N)+.5, np.arange(h)+.5); bw, bh = N/11, h/8
    C *= g.uniform(.90, 1.07, (8, 11))[(y/bh).astype(int), (x/bw).astype(int)][..., None]; d = np.minimum(np.minimum(x % bw, bw-x % bw), np.minimum(y % bh, bh-y % bh)); k = np.clip(1.6-d/2, 0, 1); C *= (1-.42*k)[..., None]; C += (.05*np.clip(1-np.abs(d-5)/2, 0, 1))[..., None]; H -= .4*k
    C *= (1-.20*np.clip(1-(y-h*.25)/(h*.16), 0, 1)*(.5+.5*soft(h, N, 9, 12, 1)))[..., None]; C *= (1-.12*np.clip((y/h-.86)/.14, 0, 1)*soft(h, N, 12, 20, .5))[..., None]      # a little dirt at the foot, a soft shade under the cap
    C, H, R, M = plain("cap", (.63, .615, .58), .9, amt=.12, grain=.05); C *= (1-.4*(np.abs((np.arange(N)+.5) % (N/11*2)-N/11) < 1.6))[None, :, None]
    plain("conc", (.68, .67, .64), .88, amt=.12, grain=.05); plain("galv", (.60, .62, .64), .42, .6, .10, .015); plain("yellow", (.97, .76, .10), .42, 0, .06, .008); plain("dark", (.085, .09, .10), .45, .2); plain("white", (.90, .91, .91), .5, 0, .03)
    def pic(name): a, w = PIC[name]; return (*view(PY, PH, a, w), *np.meshgrid((np.arange(w)+.5)/w, (np.arange(PH)+.5)/PH))
    def rect(P, x0, y0, x1, y1, c, h=None, r=None):                    # soft-edged rectangle in picture coordinates 0..1
        C, H, R, M, x, y = P; w = C.shape[1]; k = np.clip(.5+np.minimum(np.minimum(x-x0, x1-x)*w, np.minimum(y-y0, y1-y)*PH), 0, 1); C[:] = C*(1-k)[..., None]+np.array(c)*k[..., None]
        if h is not None: H[:] = H*(1-k)+h*k
        if r is not None: R[:] = R*(1-k)+r*k
    F = pic("front"); C, H, R, M, x, y = F; C[:] = np.array((.97, .76, .10))*(.96+.06*soft(PH, 256, 40))[..., None]; R[:] = .42; K = (.075, .08, .09)      # payment machine, seen from the front
    C *= (1-.25*np.clip(1-np.minimum(np.minimum(x, 1-x)*256, np.minimum(y, 1-y)*320)/3, 0, 1))[..., None]; rect(F, .06, .075, .94, .082, (.50, .34, .03), .3); rect(F, .06, .335, .94, .342, (.50, .34, .03), .3)      # door joints
    rect(F, .10, .47, .90, .965, (.16, .17, .19), .62, .5); rect(F, .115, .48, .885, .955, (.27, .285, .31), .6, .5)
    rect(F, .16, .52, .50, .66, (.80, .82, .82)); rect(F, .18, .625, .48, .648, (.12, .30, .72))
    for i in range(3): rect(F, .19, .535+i*.027, .30+.05*((i*7) % 3), .545+i*.027, (.42, .44, .46))      # label: lines, not writing
    for i in range(9): a, b = .56+.10*(i % 3), .60-.045*(i//3); rect(F, a, b, a+.075, b+.034, (.78, .79, .78), .7)      # keypad
    rect(F, .56, .638, .84, .66, (.10, .45, .22), .7); rect(F, .14, .385, .50, .45, K, .3); rect(F, .17, .41, .47, .424, (.30, .32, .34)); rect(F, .60, .38, .84, .45, (.45, .47, .49), .6, .35); rect(F, .66, .405, .78, .420, K, .2)
    for i in range(6): rect(F, .30, .15+i*.022, .70, .158+i*.022, (.42, .29, .03), .3)      # vents
    B = pic("blue"); C, H, R, M, x, y = B; C[:] = (.90, .91, .92); R[:] = .4; rect(B, .035, .03, .965, .97, (.025, .16, .60), .5); C *= (.97+.05*soft(PH, 256, 44))[..., None]
    W = pic("plate"); W[0][:] = (.60, .62, .64); rect(W, .03, .06, .97, .94, (.89, .90, .90)); W[2][:] = .45
    Q = pic("roof"); C, H, R, M, x, y = Q; C[:] = np.array((.80, .72, .55))*(.95+.08*soft(PH, 240, 46))[..., None]; R[:] = .5
    for i in range(1, 6): rect(Q, i/6-.006, 0, i/6+.006, 1, (.60, .54, .42), .4)
    maps(SHEET, np.clip(col, 0, 1), hgt, {"normal": .6, "metal": 1}, rough=np.clip(rgh, 0, 1), metal=met)
def S(strip, a, b): y, h = ROW[strip]; return (a/WIDE, (y+1.5+min(max(b, 0), 1)*(h-3))/N)      # a: metres along the strip, b: 0..1 across it
def pic(name, a, b): x, w = PIC[name]; return ((x+2+a*(w-4))/N, (PY+2+b*(PH-4))/N)
kit.S = S; Q4 = ((0, 0), (1, 0), (1, 1), (0, 1))
def box(B, c, s, strip, skip="", face={}, top=(1, 1), start=None):
    """box round c, size s; skip: sides left out (s n e w t b); face: {side: picture}; top: size of the top against the foot; start: where on the strip it begins (default: varies)"""
    c, h = Vector(c), Vector(s)/2; q = lambda i, j, k: c+Vector((i*h.x*(top[0] if k > 0 else 1), j*h.y*(top[1] if k > 0 else 1), k*h.z)); B.n += 1; o = B.n*.377 % 2 if start is None else start
    for k, p, n, L, H in (("s", (q(-1, -1, -1), q(1, -1, -1), q(1, -1, 1), q(-1, -1, 1)), -Y, s[0], s[2]), ("n", (q(1, 1, -1), q(-1, 1, -1), q(-1, 1, 1), q(1, 1, 1)), Y, s[0], s[2]), ("e", (q(1, -1, -1), q(1, 1, -1), q(1, 1, 1), q(1, -1, 1)), X, s[1], s[2]),
                          ("w", (q(-1, 1, -1), q(-1, -1, -1), q(-1, -1, 1), q(-1, 1, 1)), -X, s[1], s[2]), ("t", (q(-1, -1, 1), q(1, -1, 1), q(1, 1, 1), q(-1, 1, 1)), Z, s[0], s[1]), ("b", (q(-1, 1, -1), q(1, 1, -1), q(1, -1, -1), q(-1, -1, -1)), -Z, s[0], s[1])):
        if k not in skip: B.add(p, [pic(face[k], a, b) for a, b in Q4] if k in face else [S(strip, o+a*L, b) for a, b in Q4] if L >= H or strip == "block" else [S(strip, o+b*H, a) for a, b in Q4], n)
def post(B, x, y, z0, z1, r=.03, n=6, cap=True): B.rev([(r, z0), (r, z1)], n, c=(x, y), strip="galv", cap1=cap)

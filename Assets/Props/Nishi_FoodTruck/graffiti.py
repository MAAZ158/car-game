# The graffiti of Nishi_FoodTruck: "food truck" in katakana (Maaz's wish), drawn from brush lines with distance fields. paint() -> (h, w, 4), bottom row first; art() -> the whole texture, 1024 x 1024: graffiti, stripes for the long sides, picture for the rear, sun for the hood
import numpy as np
W, H, PX = 3.2, 1.2, 320                                                # metres, pixels a metre
FU = [[(.06, .86), (.92, .86), (.80, .46), (.36, .02)]]; BAR = [[(.02, .44), (.34, .54), (.66, .46), (1., .56)]]; TO = [[(.28, 1.), (.30, .0)], [(.30, .62), (.86, .34)]]; DO = TO+[[(.58, .98), (.70, .78)], [(.86, 1.06), (.98, .86)]]
RA = [[(.16, 1.), (.84, 1.)], [(.02, .62), (.94, .62), (.80, .28), (.32, .0)]]; TU = [[(.06, .66), (.18, .36)], [(.42, .74), (.52, .44)], [(.96, .72), (.84, .30), (.36, .0)]]; KU = [[(.38, 1.04), (.26, .70), (.02, .42)], [(.36, .80), (.94, .80), (.78, .36), (.26, .0)]]
#        letter, left, foot, width, height, turn (degrees), half line width
WORDS = ((FU, .50, .655, .43, .37, 5, .052), (BAR, .99, .665, .40, .36, 2, .056), (DO, 1.44, .640, .48, .38, -5, .052), (TO, .72, .165, .44, .40, 6, .054), (RA, 1.12, .175, .46, .37, -3, .050), (TU, 1.63, .165, .34, .34, 3, .046), (KU, 2.02, .165, .48, .39, -5, .052))
WORDS = [(p, .535+(x-.50)*1.07 if z > .5 else 1.60+(x-1.545)*1.17, .03+(z-.03)*1.03, w*(1.08 if z > .5 else 1.17), h*1.07, t, r*1.09) for p, x, z, w, h, t, r in WORDS]

def paint(soft):
    w, h = int(W*PX), int(H*PX); Y, X = (np.mgrid[0:h, 0:w]+.5)/PX; n = lambda a, b, k: soft(w, h, a, b, k); rgb, al = np.zeros((h, w, 3)), np.zeros((h, w)); rgb[:] = (.93, .90, .82)
    step = lambda d: np.clip(.5-d*PX, 0, 1)                             # inside of a distance field, one pixel soft
    def lay(m, c, a=1.):
        m = np.clip(m*a, 0, 1); k = (m/np.maximum(m+al*(1-m), 1e-6))[..., None]; rgb[:] = rgb*(1-k)+np.array(c)*k; al[:] = m+al*(1-m)
    def line(x, y, pts, r):                                             # distance to a brush line; it gets a little wider towards its end
        d = np.full(x.shape, 9.); N = len(pts)-1
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            a, b = np.array(a), np.array(b); e = b-a; t = np.clip(((x-a[0])*e[0]+(y-a[1])*e[1])/(e@e), 0, 1); d = np.minimum(d, np.hypot(x-a[0]-t*e[0], y-a[1]-t*e[1])-r*(.90+.22*(i+t)/N))
        return d
    def letter(L, dx=0, dy=0):
        S, x0, y0, ww, hh, turn, r = L; a = np.radians(turn); c, s = np.cos(a), np.sin(a); x, y = X-dx-x0-ww/2, Y-dy-y0-hh/2; x, y = c*x+s*y, c*y-s*x; x = x-.14*y                                # leaning letters
        return np.min([line(x, y, [((u-.5)*ww, (v-.5)*hh) for u, v in p], r) for p in S], axis=0)
    D = [letter(L) for L in WORDS]; ALL = np.min(D, axis=0); E = [np.min([letter(L, .0085*k, -.0085*k) for k in range(1, 8)], axis=0) for L in WORDS]; EXT = np.minimum(ALL, np.min(E, axis=0))
    r = np.random.RandomState(4); g = r.rand(h, w)
    # cloud behind the letters: spray paint, loose at its edge; drops
    c = EXT-.080-.075*(n(26, 9, 1)-.45); fog = np.clip(.5-c/.050, 0, 1); lay(np.where(fog > .97, 1, fog*(g < fog**.7)), (.10, .43, .47), .94); c2 = EXT-.052-.10*(n(18, 7, 2)-.55); lay(step(c2), (.17, .62, .62), .95)
    for _ in range(46): a, b, q = r.uniform(.12, W-.12), r.uniform(.08, H-.08), r.uniform(.004, .017); lay(step(np.hypot(X-a, Y-b)-q)*(EXT < .34), [(.10, .43, .47), (.95, .92, .84), (.98, .70, .20)][r.randint(3)])
    for a, b, l in ((.80, .22, .15), (1.30, .16, .11), (1.78, .20, .15), (2.26, .17, .12), (2.60, .30, .14)): lay(step(line(X, Y, [(a, b), (a, b-l)], .0085)), (.10, .43, .47))
    # noodle bowl with chopsticks and steam behind the first word
    bx, by = 2.41, .725; x, y = X-bx, Y-by; dome = np.maximum(np.hypot(x, y-.14)-.20, y-.135); foot = np.maximum(np.abs(x)-.085, np.abs(y+.062)-.022); rim = np.maximum(np.abs(x)-.225, np.abs(y-.145)-.022); st = np.min([line(x, y, [(.02, .12), (.30, .34)], .011), line(x, y, [(.07, .11), (.33, .28)], .011)], axis=0)
    bowl = np.min([dome, foot, rim], axis=0); soup = np.maximum(np.hypot(x/.19, (y-.17)/.055)-1, -(y-.15)/.05)*.05; both = np.min([bowl, st, soup], axis=0); lay(step(both-.040), (.96, .94, .87)); lay(step(both-.018), (.085, .075, .165))
    lay(step(st), (.93, .66, .33)); lay(step(soup), (.98, .80, .38)); lay(step(np.minimum(dome, foot)), (.84, .20, .20)); lay(step(np.maximum(dome, np.abs(y-.045-.018*np.sin(x*42))-.011)), (.97, .93, .84)); lay(step(rim), (.97, .93, .84))
    for k in (-.10, .0, .10): t = np.clip((y-.23)/.17, 0, 1); lay(step(np.maximum(np.abs(x-k-.020*np.sin(y*38+k*20))-.011*(1.15-t), np.abs(y-.315)-.085)), (.96, .94, .87))
    # letters: light edge, thick shadow side, dark outline, fill from yellow to orange, shine
    lay(step(EXT-.034), (.97, .95, .89)); lay(step(EXT-.013), (.085, .075, .165)); lay(step(np.min(E, axis=0)+.006), (.36, .16, .42))
    for L, d in zip(WORDS, D):
        lay(step(d-.013), (.085, .075, .165)); t = np.clip((Y-L[2]+.03)/(L[4]+.06)+.10*(n(40, 14, 3)-.5), 0, 1)[..., None]; lo, mi, hi = (np.array(q) for q in ((.93, .33, .16), (.99, .69, .15), (1., .93, .62))); f = np.where(t < .5, lo+(mi-lo)*t*2, mi+(hi-mi)*(t*2-1))
        lay(step(d), f); sh = letter(L, -.013, .013); lay(step(d+.002)*step(-sh-.004), (.80, .22, .15), .75); hl = letter(L, .012, -.012); lay(step(d+.011)*step(-hl-.013), (1., .99, .93), .95)
    for a, b, q in ((.22, .70, .070), (2.84, .56, .070), (.40, .46, .050), (2.14, 1.13, .045)):     # sparkles
        u, v = np.abs(X-a)/q, np.abs(Y-b)/q; e = (np.sqrt(u)+np.sqrt(v)-1)*q*.5; lay(step(e-.008), (.085, .075, .165)); lay(step(e), (1., .95, .72))
    fade = np.clip(np.minimum(np.minimum(X, W-X), np.minimum(Y, H-Y))/.03, 0, 1); al[:] *= fade; rgb *= (.93+.10*n(120, 40, 5))[..., None]; return np.clip(np.dstack([rgb, al]), 0, 1)

PINK, ORANGE, YELLOW, TEAL, PURPLE, NAVY, CREAM = (.95, .22, .52), (.98, .47, .14), (1., .79, .20), (.10, .68, .70), (.45, .20, .62), (.085, .075, .165), (.97, .95, .89)
class Canvas:
    """picture of w x h pixels that covers x0..x1, y0..y1 metres"""
    def __init__(self, w, h, x0, x1, y0, y1): self.px = w/(x1-x0); Y, X = np.mgrid[0:h, 0:w]+.5; self.X, self.Y = x0+X*(x1-x0)/w, y0+Y*(y1-y0)/h; self.rgb = np.ones((h, w, 3))*CREAM; self.al = np.zeros((h, w))
    def step(self, d): return np.clip(.5-d*self.px, 0, 1)
    def lay(self, m, c, a=1.):
        m = np.clip(m*a, 0, 1); k = (m/np.maximum(m+self.al*(1-m), 1e-6))[..., None]; self.rgb = self.rgb*(1-k)+np.array(c)*k; self.al = m+self.al*(1-m)
    def seg(self, a, b, r): a, b = np.array(a), np.array(b); e = b-a; t = np.clip(((self.X-a[0])*e[0]+(self.Y-a[1])*e[1])/(e@e), 0, 1); return np.hypot(self.X-a[0]-t*e[0], self.Y-a[1]-t*e[1])-r
    def star(self, x, y, q, c, turn=.3):
        u, v = self.X-x, self.Y-y; a = np.arctan2(v, u)+turn; k = np.abs((a*5/(2*np.pi)) % 1-.5)*2; d = np.hypot(u, v)-q*(.48+.52*k**1.3); self.lay(self.step(d-.016), NAVY); self.lay(self.step(d), c)
    def zig(self, x, y, q, c):
        p = [(x+(i-1.5)*q, y+(q*.45 if i % 2 else -q*.45)) for i in range(4)]; d = np.min([self.seg(a, b, .017) for a, b in zip(p, p[1:])], axis=0); self.lay(self.step(d-.013), NAVY); self.lay(self.step(d), c)
    def ringlet(self, x, y, q, c): d = np.abs(np.hypot(self.X-x, self.Y-y)-q)-.016; self.lay(self.step(d-.012), NAVY); self.lay(self.step(d), c)
    def out(self): return np.clip(np.dstack([self.rgb, self.al]), 0, 1)

SIDE = (-2.755, 2.70, .40, 2.58)                                        # metres that the side picture covers: x, z
def side(soft, w=1024, h=412):
    """both long sides: five stripes from the nose along the body and up at the rear, paint drips, a cloud and shapes on the cab. Free: hatch, graffiti, wheels"""
    c = Canvas(w, h, *SIDE); X, Y = c.X, c.Y; n = lambda a, b, k: soft(w, h, a, b, k)-.5; r = np.random.RandomState(8); g = r.rand(h, w)
    d = np.hypot((X-1.35)/1.0, (Y-1.86)/.92)-.62-.42*n(14, 7, 21); m = np.clip(.5-d/.10, 0, 1); t = np.clip((Y-1.35)/1.1+.5*n(9, 5, 22), 0, 1)[..., None]; c.lay(np.where(m > .97, 1, m*(g < m**.6)), np.array(PINK)*(1-t)+np.array(ORANGE)*t, .95)
    d = np.hypot((X-1.85)/.55, (Y-2.25)/.42)-.45-.6*n(18, 8, 23); m = np.clip(.5-d/.10, 0, 1); c.lay(np.where(m > .97, 1, m*(g < m**.6)), TEAL, .95); d = np.hypot((X-.66)/.24, (Y-1.62)/.32)-.62-.6*n(26, 9, 24); m = np.clip(.5-d/.12, 0, 1); c.lay(np.where(m > .97, 1, m*(g < m**.6)), TEAL, .95)
    q = .115; i, j = np.round(X/q), np.round(Y/q); size = np.clip(.048*(1-np.hypot((X-1.1)/1.1, (Y-1.30)/.55)), 0, 1); c.lay(c.step(np.hypot(X-i*q, Y-j*q)-size)*(size > .006), YELLOW)      # dots like in a comic
    cx, cz, R, H = -1.92, 1.50, .50, .172; s = np.where((X < cx) & (Y < cz), R-np.hypot(X-cx, Y-cz), np.where(X < cx, X-(cx-R), Y-(cz-R)))
    s = np.where((X >= cx) & (Y > cz), 9, s); s = s+.020*np.sin(X*3.2+.6)*np.clip((X-cx)/.6, 0, 1)
    bot = lambda x: cz-np.sqrt((R+H)**2-min(0, x-cx)**2)+.01
    drip = np.min([c.seg((x, bot(x)), (x, bot(x)-l), k) for x, l, k in ((-.62, .17, .022), (-.40, .34, .026), (.02, .12, .020), (.34, .25, .024), (.80, .15, .020), (1.02, .36, .026), (1.40, .20, .022), (2.62, .10, .018), (-1.98, .22, .022), (-2.30, .10, .020))], axis=0)
    c.lay(c.step(np.minimum(np.abs(s)-H, drip)-.040), CREAM); c.lay(c.step(np.minimum(np.abs(s)-H, drip)-.018), NAVY); c.lay(c.step(drip), PURPLE)
    for k, col in enumerate((PURPLE, PINK, ORANGE, YELLOW, TEAL)): c.lay(c.step(np.abs(s+H-(k+.5)*H*.4)-H*.2-.001), col)
    c.lay(c.step(np.abs(s-H*.78)-.007), CREAM, .75)
    c.star(.71, 2.30, .11, YELLOW); c.zig(.62, 1.92, .10, PINK); c.star(1.10, .66, .085, YELLOW, .8); c.ringlet(1.42, 2.42, .055, CREAM); c.star(1.80, 1.38, .075, CREAM, 0); c.ringlet(.62, 1.60, .06, YELLOW); c.zig(-.36, .58, .07, YELLOW); c.star(.30, .56, .07, PINK, .5); c.ringlet(-2.45, .62, .06, ORANGE); c.zig(1.18, 1.38, .085, CREAM); c.star(2.42, .76, .055, YELLOW)
    free = np.minimum(np.hypot(X+1.26, Y-.40), np.hypot(X-2.10, Y-.40)) < .497; free |= (X > -2.115) & (X < .355) & (Y > 1.236); free |= X > 2.24-np.maximum(0, Y-1.49)*.23+np.clip((1.49-Y)/.60, 0, 1)*.60; c.al[free] = 0; return c.out()

def rear(soft, w=304, h=228):
    """noodle bowl in front of a sun; y -0.866..0.866 m (left to right seen from behind), z 1.0..2.3 m"""
    c = Canvas(w, h, -.866, .866, 1.0, 2.3); x, y = c.X, c.Y-1.66; q = np.hypot(x, y); a = np.arctan2(y, x); rays = np.where((a*12/(2*np.pi)) % 1 < .5, 1, 0)[..., None]; R = .56+.05*np.cos(a*24); d = q-R
    c.lay(c.step(d-.035), CREAM); c.lay(c.step(d-.015), NAVY); c.lay(c.step(d), rays*np.array(PINK)+(1-rays)*np.array(YELLOW)); c.lay(c.step(q-.38), NAVY); c.lay(c.step(q-.36), TEAL)
    y = y+.06; dome = np.maximum(np.hypot(x, y-.05)-.235, y-.045); foot = np.maximum(np.abs(x)-.10, np.abs(y+.185)-.025); rim = np.maximum(np.abs(x)-.265, np.abs(y-.055)-.026); st = np.minimum(c.seg((.03, 1.63), (.30, 1.86), .014), c.seg((.09, 1.62), (.34, 1.80), .014)); soup = (np.hypot(x/.22, (y-.08)/.06)-1)*.06
    both = np.min([dome, foot, rim, st, soup], axis=0); c.lay(c.step(both-.022), NAVY); c.lay(c.step(st), (.93, .66, .33)); c.lay(c.step(soup), YELLOW); c.lay(c.step(np.minimum(dome, foot)), (.88, .20, .22)); c.lay(c.step(np.maximum(dome, np.abs(y+.06-.022*np.sin(x*36))-.014)), CREAM); c.lay(c.step(rim), CREAM)
    for k in (-.12, 0, .12): c.lay(c.step(np.maximum(np.abs(x-k-.022*np.sin(y*34+k*20))-.013, np.abs(y-.215)-.070)), CREAM)
    for a, b, q, col in ((-.72, 2.16, .085, YELLOW), (.72, 1.20, .085, PINK), (.70, 2.12, .06, TEAL), (-.70, 1.18, .065, ORANGE)): c.star(a, b, q, col)
    return c.out()

def hood(soft, w=704, h=228):
    """rising sun on the hood; across -0.86..0.86 m, 0 = front edge, 0.62 m = foot of the screen"""
    c = Canvas(w, h, -.86, .86, 0, .62); x, y = c.X, c.Y-.60; q = np.hypot(x, y*1.25); a = np.arctan2(y, x); k = np.floor((a+np.pi)*15/np.pi).astype(int); cols = np.array([PINK, YELLOW, TEAL, ORANGE, PURPLE])[k % 5]; edge = .73-.045*np.cos(a*30)
    d = q-edge; c.lay(c.step(d-.022), NAVY); c.lay(c.step(d), cols); c.lay(c.step(q-.27), NAVY); c.lay(c.step(q-.25), YELLOW); c.lay(c.step(q-.17), ORANGE); c.lay(c.step(q-.09), CREAM); return c.out()

def art(soft):
    """rows from the bottom: 0..383 graffiti, 384..795 side, 796..1023 rear (left 304 px) and hood (from 320 px on). Gives colour with alpha, and how much it glows"""
    a = np.zeros((1024, 1024, 4)); a[..., :3] = CREAM; a[:384] = paint(soft); a[384:796] = side(soft); a[796:, :304] = rear(soft); a[796:, 320:] = hood(soft); e = a[..., 3]*.95; e[384:] *= .62; return a, e

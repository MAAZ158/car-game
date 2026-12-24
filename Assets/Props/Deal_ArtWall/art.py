# The round picture, our own motif, painted from nothing: moon over a snowy mountain, misty hills, a lake, and a blossom branch from the left.
from deal import *
def picture(name, N=1024):
    n = N*2; y, x = np.mgrid[0:n, 0:n]; x, y = (x+.5)/n*2-1, (y+.5)/n*2-1; r = np.random.RandomState(21); nz = lambda a, b, s: soft(n, n, a, b, s)
    mix = lambda c, d, t: c+(np.array(d)-c)*np.clip(t, 0, 1)[..., None]; line = lambda f, s: np.interp(x[0], np.linspace(-1.05, 1.05, f+1), np.random.RandomState(s).rand(f+1)-.5)
    c = np.ones((n, n, 3))*np.array((.045, .185, .20)); c = mix(c, (.33, .53, .50), (.75-y)/1.15); c = mix(c, (.60, .73, .68), .30*np.clip((nz(5, 14, 1)*.6+nz(11, 30, 2)*.4-.45)*3, 0, 1)*(y > -.3))
    d = np.hypot(x-.40, y-.47); c = mix(c, (.80, .86, .76), .50*np.exp(-(d/.27)**2)); c = mix(c, (.97, .93, .80), (.150-d)/.004); c = mix(c, (.88, .85, .73), .35*(d < .148)*np.clip((nz(14, 14, 5)-.5)*4, 0, 1))
    def mount(c, px, py, slope, sd, far):
        """a snowy mountain with its top at (px, py): ridges run down from the top, the snow thins out below; far: how much haze lies on it"""
        g = np.random.RandomState(sd); dx = x-px; h = py-slope*np.abs(dx)**.80+(.035*line(46, sd)*1+.012*line(150, sd+1))[None]*np.minimum(1, np.abs(dx)*6)-y; fan = dx/(.10+np.clip(py+.03-y, 0, 2))
        rid = .5*np.interp(fan+.10*nz(9, 9, sd+3), np.linspace(-3, 3, 60), g.rand(60))+.3*np.interp(fan+.06*nz(20, 20, sd+4), np.linspace(-3, 3, 170), g.rand(170))+.2*nz(60, 40, 8); sun = np.clip(.50+.45*np.tanh(dx*7)+(rid-.5)*1.5, 0, 1); base = lambda q: np.ones((n, n, 3))*np.array(q)
        rock, snow = mix(base((.13, .30, .32)), (.36, .54, .53), sun), mix(base((.50, .66, .67)), (.96, .95, .90), sun); m = rock+(snow-rock)*np.clip(1.30-h*2.6+(rid-.5)*2.4, 0, 1)[..., None]
        m = mix(m, (.40, .58, .56), far+0*x); m = mix(m, (.55, .69, .65), (-.02-y)*3.2); return c+(m-c)*np.clip(h/.004, 0, 1)[..., None]
    c = mount(c, .50, .11, .55, 51, .38); c = mount(c, .02, .33, .66, 3, 0)
    # hills, each with trees on its edge and mist at its foot
    for base, amp, f, col, sd, tree in ((-.19, .16, 7, (.25, .44, .43), 31, .010), (-.31, .20, 6, (.15, .33, .33), 32, .022), (-.45, .22, 5, (.085, .235, .235), 33, .038)):
        e0 = base+amp*line(f, sd)+.05*line(f*4, sd+10); e = e0+tree*(.4+np.abs(line(190, sd+20))*2.2); k = np.clip((e[None]-y)/.004, 0, 1); hill = mix(np.ones((n, n, 3))*np.array(col)*(.86+.28*nz(60, 60, sd))[..., None], (.62, .75, .70), ((e0[None]-y)/.21-.10+.30*(nz(8, 20, sd+5)-.5))*.95); c = c+(hill-c)*k[..., None]
    # lake with the light of the moon
    w = np.clip((-.62-y)/.02, 0, 1); lake = mix(np.ones((n, n, 3))*np.array((.42, .60, .57)), (.05, .20, .21), (-.60-y)/.34); rip = np.clip((nz(9, 120, 41)-.55)*5, 0, 1); lake = mix(lake, (.93, .92, .78), .75*rip*np.exp(-((x-.40)/(.05+.25*(-.6-y)))**2)); lake = mix(lake, (.62, .76, .72), .22*np.clip((nz(5, 90, 42)-.6)*5, 0, 1)); c = c+(lake-c)*w[..., None]
    c = c*(1-.35*np.clip(np.hypot(x, y)-.62, 0, 1)**1.3)[..., None]
    def win(a, b, q): i, j = [slice(int(max(0, (v-q+1)/2*n)), int(min(n, (v+q+1)/2*n)+1)) for v in (b, a)]; return (i, j), x[i, j]-a, y[i, j]-b
    def stroke(p, q, r0, r1):
        (a, b), (e, f) = p, q; W, dx, dy = win((a+e)/2, (b+f)/2, np.hypot(e-a, f-b)/2+r0+.01); L = np.hypot(e-a, f-b); t = np.clip((dx+(e-a)/2)*(e-a)/L**2+(dy+(f-b)/2)*(f-b)/L**2, 0, 1); px, py = dx+(e-a)/2-t*(e-a), dy+(f-b)/2-t*(f-b); g = np.hypot(px, py); rr = r0+(r1-r0)*t
        lit = np.clip(.5+py/np.maximum(rr, 1e-5)*.5, 0, 1); c[W] = c[W]+(mix(np.ones(g.shape+(3,))*np.array((.10, .065, .05)), (.40, .28, .20), lit)-c[W])*np.clip((rr-g)/.003+.5, 0, 1)[..., None]
    tips = []
    def grow(p, a, L, w, bend, depth):
        k = max(3, int(L/.055)); pts = [p]
        for i in range(k):
            a += bend/k+r.normal(0, .10); q = (p[0]+L/k*np.cos(a), p[1]+L/k*np.sin(a)); w1 = w*(1-.75/k); stroke(p, q, w, w1); p, w = q, w1; pts.append(p)
            if depth and i and r.rand() < .72: grow(p, a+r.choice((-1, 1))*r.uniform(.5, 1.0), L*r.uniform(.28, .46), w*.62, r.uniform(-.5, .5), depth-1)
            if depth < 2: tips.append((*p, depth))
        tips.append((*p, 0))
    grow((-1.02, .28), .55, .95, .030, -.75, 2); grow((-1.0, -.12), .10, .78, .022, .55, 2); grow((-.86, .62), .10, .50, .014, -.6, 1)
    def bloom(a, b, q, t, sq):
        W, dx, dy = win(a, b, q*1.15); dy = dy/sq; g, u = np.hypot(dx, dy)/q, np.arctan2(dy, dx)+t; v = np.abs((u*5/(2*pi)) % 1-.5)*2; edge = (1-.42*v**2.6)*(1-.13*np.exp(-(v/.16)**2)); k = np.clip((edge-g)*q/.0035, 0, 1)      # v: 0 in the middle of a petal
        col = mix(np.ones(g.shape+(3,))*np.array((.98, .94, .87)), (.90, .62, .56), (1-g*1.9)); col = col*(1-.24*np.clip((v-.72)*3.6, 0, 1)*(g > .16)*(1-.4*g))[..., None]*(.93+.07*np.clip(dy/q+.6, 0, 1))[..., None]
        for i in range(9): e = t+i*2*pi/9; z = np.hypot(dx/q-.36*np.cos(e), dy/q-.36*np.sin(e)); col = mix(col, (.80, .52, .16), (.055-z)/.02)
        col = mix(col, (.70, .42, .20), (.10-g)/.03); c[W] = c[W]*(1-.30*np.clip((1.12-np.hypot(dx/q, dy/q+.10))*3, 0, 1)*(1-k))[..., None]; c[W] = c[W]+(col-c[W])*k[..., None]
    done = []
    for i in r.permutation(len(tips)):
        a, b, _ = tips[i]; a += r.normal(0, .016); b += r.normal(0, .016); q = r.uniform(.048, .072)
        if np.hypot(a, b) > .97 or np.hypot(a-.03, b-.31) < .13 or any(np.hypot(a-e, b-f) < (q+g)*.80 for e, f, g in done): continue
        if r.rand() < .84: bloom(a, b, q, r.uniform(0, 6), r.uniform(.78, 1)); done.append((a, b, q))
        else: bloom(a, b, .021, r.uniform(0, 6), 1); done.append((a, b, .021))
    c = np.clip(c, 0, 1); c = (c[::2, ::2]+c[1::2, ::2]+c[::2, 1::2]+c[1::2, 1::2])/4; maps(name, np.dstack([c, np.ones((N, N))]), None, {"rough": .55}); print("BUILT picture,", len(done), "blossoms")

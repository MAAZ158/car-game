# The car of the statue, invented for it: one solid described by formulas on a fine grid (inside < 0), in real car metres: nose at -y, ground z = 0. Left half only, mirrored.
import numpy as np
import os
STEP = float(os.environ.get("STATUE_STEP", .009)); FINE = os.environ.get("STATUE_FINE", "1") == "1"      # FINE off: the plain body the game mesh is made from, small details only in the bake
def ss(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def smax(a, b, k): h = np.clip(.5+.5*(a-b)/k, 0, 1); return b+(a-b)*h+k*h*(1-h)
def smin(a, b, k): return -smax(-a, -b, k)
def spline(xs, ys, x):
    """smooth curve through the points (cubic, no overshoot)"""
    xs, ys = np.array(xs, float), np.array(ys, float); h = np.diff(xs); d = np.diff(ys)/h; m = np.zeros(len(xs)); m[0], m[-1] = d[0], d[-1]
    for i in range(1, len(xs)-1):
        if d[i-1]*d[i] > 0: w1, w2 = 2*h[i]+h[i-1], h[i]+2*h[i-1]; m[i] = (w1+w2)/(w1/d[i-1]+w2/d[i])
    x = np.clip(x, xs[0], xs[-1]); i = np.clip(np.searchsorted(xs, x, side="right")-1, 0, len(xs)-2); t = (x-xs[i])/h[i]
    return (ys[i]*(1+2*t)*(1-t)**2+h[i]*m[i]*t*(1-t)**2+ys[i+1]*t*t*(3-2*t)+h[i]*m[i+1]*t*t*(t-1)).astype(np.float32)
def poly(px, py, pts):
    """signed distance to a polygon in a plane, inside < 0"""
    d = np.full(px.shape, 1e9, np.float32); s = np.ones(px.shape, np.float32); n = len(pts)
    for i in range(n):
        (ax, ay), (bx, by) = pts[i], pts[i-1]; ex, ey = bx-ax, by-ay; wx, wy = px-ax, py-ay; t = np.clip((wx*ex+wy*ey)/(ex*ex+ey*ey), 0, 1); d = np.minimum(d, (wx-ex*t)**2+(wy-ey*t)**2)
        c1, c2, c3 = py >= ay, py < by, ex*wy > ey*wx; s = np.where((c1&c2&c3)|(~c1&~c2&~c3), -s, s)
    return s*np.sqrt(d)
WY, WZ, WR = (-1.34, 1.36), .345, .352                                 # wheels: places along the car, height, radius
def solid():
    xs, ys, zs = np.arange(-.05, 1.12, STEP, np.float32), np.arange(-2.42, 2.40, STEP, np.float32), np.arange(-.03, 1.30, STEP, np.float32)
    X, Y = np.meshgrid(xs, ys, indexing="ij"); A = np.abs(X)
    # upper side of the body as a height over (x, y)
    c = spline([-2.4, -2.25, -2.0, -1.6, -1.2, -.85, -.3, .6, 1.2, 1.7, 2.1, 2.3], [.39, .445, .535, .665, .775, .85, .87, .89, .92, .915, .885, .85], Y)
    fx = spline([-2.3, -1.9, -1.34, -.8, 0, 1.36, 2.2], [.66, .74, .80, .82, .84, .82, .74], Y); amp = spline([-2.3, -2.0, -1.7, -1.34, -.95, -.5, .2, .8, 1.36, 1.9, 2.3], [.0, .02, .075, .125, .09, .045, .03, .06, .09, .04, .0], Y)
    H = c+amp*np.exp(-((A-fx)/.20)**2)-.10*np.clip((A-fx-.02)/.25, 0, 2)**2
    rx = spline([-2.25, -1.9, -1.4, -.85, -.5], [.20, .33, .47, .62, .66], Y); H = H+.036*(1-ss(rx-.012, rx+.045, A))*ss(-2.28, -2.0, Y)*(1-ss(-.7, -.45, Y))      # raised middle of the bonnet between two creases
    H = H-.016*np.exp(-((A-.0)/.10)**2)*ss(-2.2, -1.9, Y)*(1-ss(-1.2, -.9, Y))
    gx, gy = np.gradient(H, STEP); top = (Y*0+H), np.sqrt(1+gx**2+gy**2)
    X, Y, Z = np.meshgrid(xs, ys, zs, indexing="ij"); A = np.abs(X); f = (Z-top[0][..., None])/top[1][..., None]
    # sides: width by length and height, waisted behind the front wheel, tucked in at the sill
    w = spline([-2.4, -2.0, -1.7, -1.34, -.9, -.3, .5, 1.36, 1.9, 2.4], [.90, .945, .975, .99, .965, .945, .965, 1.0, .975, .90], Y)-.10*np.clip((.42-Z)/.3, 0, 1)**2-.34*np.clip(Z-.70, 0, 1)**1.6
    w = w-.045*np.exp(-((Z-.50-.05*(Y+.2))/.095)**2)*ss(-.95, -.55, Y)*(1-ss(.35, .8, Y))+.018*np.exp(-((Z-.235)/.05)**2)*ss(-.95, -.8, Y)*(1-ss(.8, .95, Y))
    f = smax(f, A-w, .05)
    # nose: rounded in plan, leading edge at z = .50, drawn in below it
    lean = lambda z: spline([.0, .17, .24, .31, .395, .45, .52, .64, 1.3], [.05, .045, .055, .075, .02, .0, .03, .13, .9], z)
    yf = -2.27+.40*(A/.95)**2.7+.05*(A/.95)**8+lean(Z); f = smax(f, (yf-Y)*.93, .035)
    yb = 2.22-.30*(A/.95)**2.6-.25*np.clip(Z-.55, 0, 1)-.4*np.clip(.45-Z, 0, 1); f = smax(f, (Y-yb)*.95, .05)
    f = smax(f, .125-Z, .02)
    # cabin
    yy = Y+.20*(A/.7)**2; hc = spline([-1.05, -.80, -.4, 0, .25, .55, .95, 1.4, 1.8, 2.3], [.74, .865, 1.065, 1.205, 1.24, 1.23, 1.15, 1.01, .89, .80], yy); g = (Z-hc)*.88
    wc = spline([-1.1, -.6, 0, .6, 1.2, 1.9], [.80, .79, .775, .76, .70, .58], Y)-.62*(Z-.86)-.25*np.clip(Z-1.05, 0, 1)**1.5; cab = np.maximum(smax(g, (A-wc)*.86, .045), np.maximum(np.maximum(-1.0-yy, yy-2.05), .60-Z))
    body = smin(f, cab, .022)
    # glass set back a little: windscreen and side windows
    pane = lambda d, e=.010: 1-ss(-e, e, d)
    ws = np.maximum(np.maximum(A-(wc-.055), -.77-yy), yy-.02); body = body+.020*pane(ws)*(cab < .06)*(Z > hc-.08)
    sw = poly(Y, Z, [(-.56, .935), (-.05, 1.13), (.35, 1.155), (.64, 1.10), (.76, .96), (.0, .93)]); body = body+.020*pane(sw)*(A > wc-.10)*(A > .42)
    # lamps: swept back over the front corners, deep edge with a lens and two bars inside
    lp = [(.42, -2.13), (.60, -2.075), (.80, -1.90), (.905, -1.66), (.885, -1.44), (.73, -1.66), (.55, -1.91)]; d = poly(A, Y, lp); up = Z > .40; body = body+FINE*up*(.075*pane(d, .008)-.045*pane(d+.040, .010))
    ln = np.abs((A-.44)*.79-(Y+2.115)*.61); body = body+FINE*up*.026*pane(np.maximum(d+.046, np.abs((A*.79-Y*.61)-(.66*.79+1.86*.61+.03))-.012), .006)
    # mouth, side intakes with a slanting fin, splitter
    fr = Y < -1.55; mo = poly(A, Z, [(-.1, .240), (.46, .240), (.63, .345), (.53, .380), (.36, .352), (-.1, .345)]); it = poly(A, Z, [(.57, .245), (.845, .255), (.875, .37), (.74, .425), (.70, .36)])
    body = np.where(fr, np.maximum(body, -np.maximum(mo, Y-(yf+.16))), body); body = np.where(fr, np.maximum(body, -np.maximum(it, Y-(yf+.10))), body)
    slat = np.maximum(np.maximum(np.abs(Z-.305)-.010, yf+.055-Y), np.maximum(Y-yf-.2, A-.60)); body = np.minimum(body, np.where(fr&FINE, slat, 9))
    sp = smax(smax(np.abs(Z-.195)-.020, (-2.27+.40*(A/.95)**2.7+.05*(A/.95)**8-.012)-Y, .012), np.maximum(A-.95, Y+1.70), .012); body = smin(body, sp, .012)
    # shut lines, sill, vent behind the front wheel
    line = lambda d: FINE*.014*np.exp(-(d/.0085)**2); side = A > .55
    door = np.abs(Y+.60-.10*np.sin((Z-.25)*3.2)); body = body+side*(Z < .86)*(Z > .27)*line(door)+side*(Y > -.60)*(Y < .75)*line(Z-.27)+side*(Z < .9)*(Z > .27)*line(Y-.75-.2*(Z-.27))
    bl = np.abs(A-spline([-2.0, -1.55, -1.2, -.8], [.40, .69, .705, .70], Y)); body = body+(Z > .5)*(Y > -1.95)*(Y < -.80)*line(bl)*.8
    vt = poly(Y, Z, [(-.86, .36), (-.70, .46), (-.655, .62), (-.74, .60), (-.84, .48)]); body = body+FINE*side*.05*pane(vt, .008)
    # wheels in their arches
    for k, wy in enumerate(WY):
        R = np.sqrt((Y-wy)**2+(Z-WZ)**2); arch = np.maximum(R-.395, .69-A); body = smax(body, -arch, .012)
        body = body-FINE*.012*np.exp(-((R-.428)/.016)**2)*(A > .8)*(Z > .16)
        xo = (.965, .985)[k]; t = np.arctan2(Z-WZ, Y-wy); tyre = smax(smax(R-WR, A-xo, .03), xo-.26-A, .02); dish = np.maximum(R-.272, xo-.115-A); wh = smax(tyre, -dish, .008); wh = wh+FINE*.010*np.exp(-((R-.285)/.006)**2)*(A > xo-.05)
        if not FINE: wh = np.minimum(wh, smax(R-.28, np.abs(A-(xo-.075))-.03, .01))
        for j in range(5 if FINE else 0):                                             # five double spokes
            for sg in (-1, 1):
                a0, a1 = pi2*j/5+.31+sg*.13, pi2*j/5+.31+sg*.175; p, q = (wy+.05*np.cos(a0), WZ+.05*np.sin(a0)), (wy+.282*np.cos(a1), WZ+.282*np.sin(a1)); ex, ey = q[0]-p[0], q[1]-p[1]; u = np.clip(((Y-p[0])*ex+(Z-p[1])*ey)/(ex*ex+ey*ey), 0, 1)
                dd = np.sqrt((Y-p[0]-ex*u)**2+(Z-p[1]-ey*u)**2)-(.021-.006*u); wh = smin(wh, smax(dd, np.abs(A-(xo-.050+.026*u))-.022, .010), .008)
        hub = smax(R-.062, np.abs(A-(xo-.055))-.030, .012); body = np.minimum(body, smin(wh, hub, .010))
        body = np.minimum(body, np.maximum(np.maximum(R-.12, A-(xo-.2)), .4-A))      # axle: one closed piece
    return xs, ys, zs, body.astype(np.float32)
pi2 = 2*np.pi

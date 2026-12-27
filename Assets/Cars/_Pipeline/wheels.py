# Used by raw.py when Meshy fused the wheels to the body: finds the four wheels by the round bottom of their tyres, cuts them out and closes the
# arches with a plain black liner. Works in Meshy's own units, front +Y. Stops when the four wheels are not clear; it never guesses.
import bpy, numpy as np
from common import C as CAR, arr, load_tex, sample, source
MARGIN = .02                                                           # metres around the tyre
def circle(p):
    """circle through the points (least squares, the worst third dropped in steps): centre, radius, largest miss of the kept points"""
    for left in (1, .9, .8, .67):
        if left < 1: p = p[np.argsort(d)[:int(len(p0)*left)]]
        else: p0 = p
        a, b, c = np.linalg.lstsq(np.c_[2*p, np.ones(len(p))], (p**2).sum(1), rcond=None)[0]; r = np.sqrt(c+a*a+b*b); d = abs(np.hypot(p[:, 0]-a, p[:, 1]-b)-r)
    return a, b, r, d.max()
def find(P):
    """{FL, FR, RL, RR: (y, z, radius, inner |x|, outer |x|)}"""
    if "wheels" in CAR: return {k: tuple(CAR["wheels"][k[0]]) for k in ("FL", "FR", "RL", "RR")}      # opt-in: measured by hand, same left and right, for steered front wheels
    W, L, z0 = abs(P[:, 0]).max(), np.ptp(P[:, 1]), P[:, 2].min(); ym = (P[:, 1].min()+P[:, 1].max())/2; out = {}; bad = []
    for k in ("FL", "FR", "RL", "RR"):
        s, e = (1 if k[1] == "R" else -1), (1 if k[0] == "F" else -1); q = P[(P[:, 0]*s > .7*W) & ((P[:, 1]-ym)*e > 0)]; low = q[q[:, 2] < z0+.012*L]
        if len(low) < 20: bad.append(k+": nothing reaches the ground"); continue
        y = np.median(low[:, 1]); q = q[(abs(q[:, 1]-y) < .08*L) & (q[:, 2] < z0+.03*L)]; g = np.floor(q[:, 1]/(.002*L)).astype(int)
        a, b, r, miss = circle(np.array([q[g == i][q[g == i][:, 2].argmin(), 1:] for i in np.unique(g)]))
        rad = np.hypot(P[:, 1]-a, P[:, 2]-b); t = abs(P[(P[:, 0]*s > CAR.get("wheel_inner", .4)*W) & (rad > .8*r) & (rad < 1.02*r) & (P[:, 2] < b-.6*r), 0])      # the tyre near the ground, clear of the body
        if not (.05*L < r < .125*L and miss < .03*r and len(t) > 20 and .3 < np.ptp(t)/r < 1.4): bad.append("%s: not round enough (radius %.3f of the length, off by %.0f %%)" % (k, r/L, 100*miss/r)); continue
        out[k] = (a, b, r, *np.percentile(t, (.5, 99.5)))
    if len(out) == 4:
        v = np.array([out[k] for k in ("FL", "FR", "RL", "RR")])
        if np.ptp(v[:, 2]) > .12*v[:, 2].mean(): bad.append("the four radii differ: %s" % v[:, 2].round(4))
        if abs(v[[0, 2]]-v[[1, 3]])[:, :2].max() > .015*L: bad.append("left and right are not opposite each other")
    if bad: raise SystemExit("STOP: the wheels are fused to the body and not clear enough to cut out (%d/4): %s" % (len(out), "; ".join(bad)))
    return out
def islands(F, n):
    p = np.arange(n)
    while True:                                                        # smallest vertex number spreads over each island
        q = p.copy(); m = p[F].min(1)
        for i in range(3): np.minimum.at(q, F[:, i], m)
        q = q[q]
        if (q == p).all(): return p[F[:, 0]]
        p = q
def cut(o):
    """cuts the wheels out of the mesh object; returns raw.py's wheel table {corner: (name, centre, diameter, lowest, highest corner)}"""
    P, F, U = arr(o.data); w = find(P); m = MARGIN*((w["FL"][0]+w["FR"][0]-w["RL"][0]-w["RR"][0])/2)/2.8; u = m/MARGIN; arch = CAR.get("clean_arch", {}); C = P[F].mean(1); kill = np.zeros(len(F), bool); tab = {}; newP, newF, n = [], [], len(P)
    tyre = np.zeros(len(F), bool); circle = lambda k: (np.mean([w[k[0]+q][0] for q in "LR"]), -CAR["fit"]["z"][0], arch[k[0]]["radius"]*u)      # clean_arch: centre and radius, before the fit
    for k, (y, z, r, x0, x1) in w.items():
        s = 1 if k[1] == "R" else -1; R, a, b = r+m, x0-m, arch[k[0]]["x"]/CAR["fit"]["x"] if k[0] in arch and "wheels" not in CAR else x1+.1*m; X = C[:, 0]*s      # the fender skin starts right outside the tyre: no margin there
        rad = np.hypot(C[:, 1]-y, C[:, 2]-z); kill |= (rad < R) & (X > a) & (X < b)
        if k[0] in arch: cy, cz, g = circle(k); kill |= (np.hypot(C[:, 1]-cy, C[:, 2]-cz) < g) & (X > a) & (X < b)      # the old arch skin would hide the new liner
        tyre |= (rad > .85*r) & (rad < r) & (X > a) & (X < b) & (C[:, 2] < z-.5*r); tab[k] = ("", np.array([s*(x0+x1)/2, y, z]), 2*r, np.array([min(s*a, s*b), y-R, z-R]), np.array([max(s*a, s*b), y+R, z+R]))
        if "wheels" in CAR and k[0] in arch:                            # a big fender triangle that only starts inside the arch stays (split.py trims it exactly); what hangs below the sill is steered tyre
            far = np.hypot(P[F][..., 1]-cy, P[F][..., 2]-cz).max(1) > g; q = np.cross(P[F[:, 1]]-P[F[:, 0]], P[F[:, 2]]-P[F[:, 0]]); near = (abs(C[:, 1]-cy) < 1.5*g) & (X > a) & (X < b)
            kill &= ~(near & far & (abs(q[:, 0]) > .6*np.linalg.norm(q, axis=1)) & (rad > r)); kill |= near & (C[:, 2] < z-.645*r) & (not CAR.get("cut_wheels"))
    kill0 = kill.copy(); lab = islands(F[~kill], len(P)); ids = np.where(~kill)[0]; od = np.argsort(lab); ids, lab = ids[od], lab[od]
    for part in np.split(ids, np.where(np.diff(lab))[0]+1):            # crumbs of the wheels that are loose now
        q = P[F[part]].reshape(-1, 3); kill[part] |= any((q > t[3]-e).all() and (q < t[4]+e).all() for k, t in tab.items() for e in [m*(1+CAR.get("wheel_cut_margin", {}).get(k[0], 0)/MARGIN)])
    T = load_tex(source("*_texture.png")); c = sample(T, U[tyre].mean(1)).max(1); black = U[tyre].mean(1)[np.argsort(c)[len(c)//4]]
    for k, (y, z, r, x0, x1) in w.items():
        s = 1 if k[1] == "R" else -1; R, a, b = r+m, x0-m, x1+.1*m; keep = P[np.unique(F[~kill])]; ends = []; Y = lambda v: v
        if k[0] in arch: y, z, R = circle(k); R += .006*u; b = arch[k[0]]["x"]/CAR["fit"]["x"]; Y = lambda v, y=y, c=1.4 if k[0] == "F" else -1.4: np.interp((v-y)/u+c, *np.array(CAR["fit"]["y"])[:, ::-1].T)      # just behind the edge split.py trims the fender to, and round after the fit, which squeezes the overhangs
        for e in (1, -1):                                              # the liner ends where the body ends, in front of and behind the wheel
            q = keep[(keep[:, 0]*s > a) & ((keep[:, 1]-y)*e > R) & ((keep[:, 1]-y)*e < 1.4*R), 2]; ends.append(np.arcsin(np.clip((np.percentile(q, 1) if len(q) else z)-z, -(arch[k[0]]["low"]*u if "low" in arch.get(k[0], {}) else .7*R), 0)/R))      # "low" (clean_arch, metres): the liner goes no lower than this below the axle
        t = np.linspace(ends[0], np.pi-ends[1], 33); i = np.arange(32)
        if k[0] in arch:                                               # the liner's outer edge follows the fender edge: farthest body point within 3 cm, averaged over its neighbours
            q = keep[(keep[:, 0]*s > .8*b) & (np.hypot(keep[:, 1]-y, keep[:, 2]-z) < R+.02*u)]; D = np.hypot(q[:, 1]-(y+R*np.cos(t))[:, None], q[:, 2]-(z+R*np.sin(t))[:, None]) < .03*u
            e = np.where(D.any(1), np.where(D, q[:, 0]*s, 0).max(1)-.004*u, b); b = np.convolve(np.pad(e, 1, "edge"), [1/3]*3, "valid"); print("LINER", k, (b*CAR["fit"]["x"]).round(3).tolist())
        ring = lambda x, f: np.c_[np.full(33, s*x), Y(y+f*R*np.cos(t)), z+f*R*np.sin(t)]
        rows = [ring(x, 1) for x in np.linspace(b, a, 5)]; wide = ring(a, arch.get(k[0], {}).get("wall", 1.3)); lo = rows[-1][[-1, 0]]; lo = lo[np.argsort(lo[:, 1])]; wide[:, 2] = np.maximum(wide[:, 2], np.interp(wide[:, 1], lo[:, 1], lo[:, 2])); mid = wide[[0, -1]].mean(0); rows += [mid+(wide-mid)*f for f in (1, .75, .5, .25, 0)]      # barrel, then the flat wall behind the wheel (wider: some arches are bigger than the tyre)
        for j in range(len(rows)-1):
            if j == 4: continue                                # barrel and wall are two pieces
            g, h = n+j*33, n+(j+1)*33; q = np.r_[np.c_[g+i, h+i, h+i+1], np.c_[g+i, h+i+1, g+i+1]][:32 if j == len(rows)-2 else 64]
            if j == len(rows)-2: q = np.c_[g+i, np.full(32, h), g+i+1]
            newF.append(q if s < 0 else q[:, ::-1])
        newP += rows; n += 33*len(rows)
    P2, F2 = np.concatenate([P]+newP), np.concatenate(newF); wall = np.concatenate(newF[:4]); N = np.cross(P2[wall[:, 1]]-P2[wall[:, 0]], P2[wall[:, 2]]-P2[wall[:, 0]]); t = tab["FL"][1]
    assert ((t-P2[wall].mean(1))[:, 1:]*N[:, 1:]).sum(1).min() > 0, "liner faces the wrong way"
    F3 = np.r_[F[~kill], F2]; U3 = np.r_[U[~kill], np.tile(black, (len(F2), 3, 1))]; used = np.unique(F3); re = -np.ones(len(P2), int); re[used] = np.arange(len(used)); me = bpy.data.meshes.new(o.data.name+"_cut")
    me.from_pydata(P2[used].tolist(), [], re[F3].tolist()); me.uv_layers.new(name=o.data.uv_layers[0].name).data.foreach_set("uv", U3.reshape(-1)); [me.materials.append(x) for x in o.data.materials]; o.data = me
    print("RAW fused wheels: 4/4 cut out,", kill.sum(), "faces off (", (kill & ~kill0).sum(), "crumbs ), liner", len(F2), {k: np.round(v, 4).tolist() for k, v in w.items()}); return tab

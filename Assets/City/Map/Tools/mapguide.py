"""Labelled navigation map + checkpoint guide for playtesting (renders from out/roads.json + out/markers.json)."""
import json, math, re
import numpy as np, cv2, cairocffi as cairo

D = json.load(open("out/roads.json")); M = json.load(open("out/markers.json"))
TER = np.load("out/_ter.npy"); COL = cv2.imread("out/colormap.png")[:, :, ::-1]
W = 3000; S = W / 9500.0
def px(x, z): return ((x + 4750) * S, (z + 4750) * S)
FONT = "Inter"
class _E:
    def __init__(s_, t): s_.x_bearing, s_.y_bearing, s_.width, s_.height = t[0], t[1], t[2], t[3]

# ---------------------------------------------------------------- background: colour map + hillshade, dimmed
gy, gx = np.gradient(TER.astype(np.float32), 4.0)
az, alt = math.radians(315), math.radians(45)
shade = np.clip(math.sin(alt) + math.cos(alt) * (-gx * math.sin(az) + gy * math.cos(az)) * 1.2, 0, 1.4)
col = COL.astype(np.float32) / 255.0
water = (np.abs(COL.astype(int) - [12, 84, 92]).sum(2) < 12)
bg = col * (0.55 + 0.45 * shade[..., None])
bg[water] = [0.16, 0.36, 0.48]
bg = (bg * 0.78 + 0.06)
bg = cv2.resize((np.clip(bg, 0, 1) * 255).astype(np.uint8), (W, W), interpolation=cv2.INTER_LINEAR)
H = W; PW = 1050; TW = W + PW
surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, TW, H)
buf = np.ndarray(shape=(H, TW, 4), dtype=np.uint8, buffer=surf.get_data())
buf[...] = 0; buf[:, :W, 0] = bg[..., 2]; buf[:, :W, 1] = bg[..., 1]; buf[:, :W, 2] = bg[..., 0]; buf[..., 3] = 255
buf[:, W:, 0] = 26; buf[:, W:, 1] = 20; buf[:, W:, 2] = 16
surf.mark_dirty()
c = cairo.Context(surf)

def text(x, y, s, size, rgb=(1, 1, 1), bold=True, outline=(0, 0, 0), ow=4, anchor="c", alpha=1.0, angle=0.0):
    c.save(); c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size); ext = _E(c.text_extents(s))
    c.translate(x, y); c.rotate(angle)
    dx = {"c": -ext.width / 2 - ext.x_bearing, "l": 0, "r": -ext.width - ext.x_bearing}[anchor]
    dy = -ext.height / 2 - ext.y_bearing
    c.move_to(dx, dy); c.text_path(s)
    if outline:
        c.set_source_rgba(*outline, alpha); c.set_line_width(ow); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve()
    c.set_source_rgba(*rgb, alpha); c.fill(); c.restore(); c.new_path()
    return ext

def boxlabel(x, y, s, size=22, fg=(1, 1, 1), bgc=(0.07, 0.08, 0.11), border=(1, 1, 1)):
    c.save(); c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(size)
    e = _E(c.text_extents(s)); pw, ph = e.width + 14, size + 10
    c.rectangle(x - pw / 2, y - ph / 2, pw, ph); c.set_source_rgba(*bgc, 0.92); c.fill_preserve()
    c.set_source_rgba(*border, 0.9); c.set_line_width(1.5); c.stroke()
    c.move_to(x - e.width / 2 - e.x_bearing, y - e.height / 2 - e.y_bearing); c.set_source_rgb(*fg); c.show_text(s); c.new_path(); c.restore(); c.new_path()

# ---------------------------------------------------------------- grid (A–J west→east, 1–10 north→south)
CELL = 950 * S
c.set_line_width(1.2); c.set_source_rgba(1, 1, 1, 0.18)
for i in range(1, 10):
    c.move_to(i * CELL, 0); c.line_to(i * CELL, H); c.move_to(0, i * CELL); c.line_to(W, i * CELL)
c.stroke()
for i in range(10):
    for j in range(10):
        text(i * CELL + 22, j * CELL + 18, f"{'ABCDEFGHIJ'[i]}{j + 1}", 17, rgb=(1, 1, 1), alpha=0.45, ow=3, anchor="c")

# ---------------------------------------------------------------- roads
MOUNT = {"skyline", "exit", "hillclimb", "pass"}
def style(r):
    cls, mode = r["cls"], r["mode"]
    if mode == "tunnel": return (0.62, 0.45, 0.95), None, True
    if mode == "elevated" or cls == "elevated": return (0.96, 0.72, 0.18), (0.30, 0.20, 0.0), False
    if cls == "highway": return (0.30, 0.33, 0.40), (0.85, 0.86, 0.9), False
    if cls in MOUNT: return (0.88, 0.55, 0.22), (0.22, 0.12, 0.04), False
    if cls == "circuit": return (0.35, 0.78, 0.45), (0.05, 0.2, 0.08), False
    if cls == "alley": return (0.70, 0.62, 0.86), None, False
    return (0.80, 0.82, 0.86), (0.18, 0.19, 0.22), False
def path(r):
    p = r["points"]; c.new_path(); c.move_to(*px(p[0][0], p[0][2]))
    for q in p[1:]: c.line_to(*px(q[0], q[2]))
RANKO = {"alley": 0, "local": 1, "exit": 1, "hillclimb": 1, "connector": 2, "circuit": 2, "arterial": 3, "pass": 4, "skyline": 4, "highway": 5, "elevated": 6}
roads = sorted(D["roads"], key=lambda r: ({"tunnel": -1, "ground": 0, "bridge": 1, "elevated": 2}[r["mode"]], RANKO.get(r["cls"], 1)))
c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
for r in roads:
    fill, casing, dashed = style(r); w = max(r["width"] * S, 4.5)
    if dashed:
        path(r); c.set_dash([10, 7]); c.set_source_rgba(*fill, 0.95); c.set_line_width(max(w * 0.55, 5)); c.stroke(); c.set_dash([]); continue
    if r["mode"] == "bridge":
        path(r); c.set_source_rgb(1, 1, 1); c.set_line_width(w + 7); c.stroke()
    elif casing:
        path(r); c.set_source_rgb(*casing); c.set_line_width(w + 3); c.stroke()
    path(r); c.set_source_rgb(*fill); c.set_line_width(w); c.stroke()

# ---------------------------------------------------------------- districts (plan units → studs)
def pu(x, y): return px(x * 7.91667 - 4750, y * 7.91667 - 4750)
DIST = [("KUMOGIRI RANGE", 330, 75, 50), ("MOUNT HAKUREN", 1040, 70, 44), ("Mountain Lake", 480, 128, 24),
        ("HANAZONO", 150, 385, 40), ("Sakura Lake", 262, 318, 24), ("KITA", 395, 500, 34), ("NISHI", 360, 705, 30),
        ("FARMLAND", 110, 690, 34), ("GINMON", 470, 862, 38), ("MIDTOWN", 590, 720, 32), ("TUNNEL HILL", 565, 425, 26),
        ("Drift car parks", 412, 690, 20), ("TEKKO YARD", 175, 975, 30), ("YUHI BEACH", 150, 1135, 34),
        ("HANAMORI", 800, 1035, 40), ("SAKURA FOREST", 850, 1170, 28), ("MINATO DOCKS", 1060, 790, 26),
        ("HANAMORI II", 1115, 430, 24), ("Bay", 1180, 700, 26), ("SHINBAYA CORE", 850, 700, 46), ("(real streets in M3)", 850, 745, 22),
        ("KIRIGAOKA", 920, 380, 42), ("(real streets in M3)", 920, 420, 22), ("Bamboo Village", 432, 372, 18)]
for s_, x, y, sz in DIST:
    X, Y = pu(x, y); text(X, Y, s_, sz, rgb=(1, 1, 1), alpha=0.88 if sz >= 30 else 0.8, ow=6 if sz >= 30 else 4)

# ---------------------------------------------------------------- main road names along the road
NAMED = {}
for r in D["roads"]:
    base = re.sub(r"_(\d+|br\d+)$", "", r["id"])
    if r["cls"] in ("highway", "pass", "skyline", "arterial", "elevated", "circuit", "connector") and r["mode"] != "tunnel":
        if base not in NAMED or len(r["points"]) > len(NAMED[base]["points"]): NAMED[base] = r
for base, r in NAMED.items():
    p = r["points"]
    if len(p) < 14: continue
    k = len(p) // 2; a = px(p[k - 3][0], p[k - 3][2]); b = px(p[k + 3][0], p[k + 3][2])
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    if ang > math.pi / 2: ang -= math.pi
    if ang < -math.pi / 2: ang += math.pi
    nm = re.sub(r" Bridge$", "", r["name"]) if r["mode"] != "bridge" else r["name"]
    text(*px(p[k][0], p[k][2]), nm, 15, rgb=(1, 1, 1), ow=3.5, angle=ang)
for r in D["roads"]:
    if r["mode"] == "tunnel":
        p = r["points"]; k = len(p) // 2
        text(*px(p[k][0], p[k][2]), r["name"] + " (tunnel)", 15, rgb=(0.85, 0.75, 1), ow=3.5)

# ---------------------------------------------------------------- dealerships, home spawns, marketplace, falls, dead ends, race starts
for d in M["dealership_plots"]:
    X, Y = px(d["pos"][0], d["pos"][2]); c.rectangle(X - 9, Y - 9, 18, 18); c.set_source_rgb(0.55, 0.36, 0.95); c.fill_preserve()
    c.set_source_rgb(1, 1, 1); c.set_line_width(1.5); c.stroke(); text(X, Y + 20, d["id"], 13, rgb=(0.85, 0.78, 1), ow=3)
areas = {}
for s_ in M["spawns"]: areas.setdefault(s_["area"], []).append(s_["pos"])
for a, ps in areas.items():
    ps = np.array(ps); X, Y = px(ps[:, 0].mean(), ps[:, 2].mean())
    c.new_sub_path(); c.arc(X, Y, 14, 0, 2 * math.pi); c.set_source_rgb(1, 0.85, 0.2); c.fill_preserve(); c.set_source_rgb(0.25, 0.18, 0); c.set_line_width(2); c.stroke()
    text(X, Y, a, 13, rgb=(0.2, 0.14, 0), outline=None)
mk = M["marketplace"]; X, Y = px(mk["center"][0], mk["center"][2]); w_, d_ = mk["size"][0] * S, mk["size"][1] * S
c.rectangle(X - w_ / 2, Y - d_ / 2, w_, d_); c.set_source_rgba(0.2, 0.75, 0.9, 0.35); c.fill_preserve(); c.set_source_rgb(0.2, 0.75, 0.9); c.set_line_width(3); c.stroke()
text(X, Y + d_ / 2 + 16, "MARKETPLACE", 18, rgb=(0.75, 0.95, 1), ow=4)
wf = M["waterfall"]; X, Y = px(wf["top"][0], wf["top"][2])
c.new_sub_path(); c.arc(X, Y, 12, 0, 2 * math.pi); c.set_source_rgb(0.4, 0.85, 1); c.fill(); text(X + 16, Y - 16, "Ryusei Falls", 18, rgb=(0.7, 0.93, 1), ow=4, anchor="l")
for de in M["dead_ends"]:
    X, Y = px(de["pos"][0], de["pos"][2])
    if de["kind"] == "osm_stub":
        c.save(); c.translate(X, Y); c.rotate(math.atan2(de["look"][2], de["look"][0]) + math.pi / 2)
        c.rectangle(-11, -4, 22, 8); c.set_source_rgb(0.95, 0.25, 0.2); c.fill_preserve(); c.set_source_rgb(1, 1, 1); c.set_line_width(1.5); c.stroke(); c.restore()
    else:
        c.new_sub_path(); c.arc(X, Y, 7, 0, 2 * math.pi); c.set_source_rgb(1, 1, 1); c.fill_preserve(); c.set_source_rgb(0.2, 0.2, 0.2); c.set_line_width(1.5); c.stroke()
for nm, p in M["race_starts"].items():
    X, Y = px(p[0], p[2]); c.move_to(X, Y + 12); c.line_to(X, Y - 14); c.set_source_rgb(1, 1, 1); c.set_line_width(2.5); c.stroke()
    for i in range(3):
        for j in range(2):
            c.rectangle(X + i * 5, Y - 14 + j * 5, 5, 5); c.set_source_rgb(*(((0, 0, 0) if (i + j) % 2 else (1, 1, 1)))); c.fill()

# ---------------------------------------------------------------- junction labels (as on the in-game signs)
J = M["junctions"]; JPOS = {k: px(v[0], v[2]) for k, v in J.items()}
RBD = {"RB1": 200, "RB2": 200, "RB3": 280, "RB4": 200, "RB5": 220, "RB6": 200, "RB7": 200}
BUILT = set(RBD) | {"HC", "X1", "U1", "U6", "B3", "B4"}
PENDING = {"IC1", "IC2", "IC3", "U3", "U7"}
NOTNEEDED = {"U2", "U4", "U5"}
for k, d in RBD.items():
    X, Y = JPOS[k]; r = d / 2 * S
    c.new_sub_path(); c.arc(X, Y, r, 0, 2 * math.pi); c.set_source_rgb(0.15, 0.15, 0.17); c.set_line_width(40 * S + 4); c.stroke()
    c.new_sub_path(); c.arc(X, Y, r - 20 * S, 0, 2 * math.pi); c.set_source_rgb(0.35, 0.75, 0.4); c.fill()
for k, half in (("HC", 60), ("X1", 80)):
    X, Y = JPOS[k]; c.rectangle(X - half * S, Y - half * S, 2 * half * S, 2 * half * S); c.set_source_rgb(0.8, 0.82, 0.86); c.fill()
for k in ("U1", "U6"):  # 200-stud covered underpasses: dark box along the ground road
    v = J[k]; best = None
    for r in D["roads"]:
        if r["mode"] != "ground": continue
        P = np.array(r["points"]); d_ = np.hypot(P[:, 0] - v[0], P[:, 2] - v[2]); i = int(d_.argmin())
        if best is None or d_[i] < best[0]: best = (d_[i], P, i)
    _, P, i = best; a = P[max(i - 3, 0)]; b = P[min(i + 3, len(P) - 1)]
    ang = math.atan2(b[2] - a[2], b[0] - a[0]); X, Y = JPOS[k]
    c.save(); c.translate(X, Y); c.rotate(ang); c.rectangle(-100 * S, -45 * S, 200 * S, 90 * S)
    c.set_source_rgb(0.35, 0.35, 0.4); c.fill_preserve(); c.set_source_rgb(1, 1, 1); c.set_line_width(2); c.stroke(); c.restore()
for k in PENDING:
    X, Y = JPOS[k]; c.new_sub_path(); c.set_dash([8, 6]); c.arc(X, Y, 30, 0, 2 * math.pi)
    c.set_source_rgb(1, 0.6, 0.15); c.set_line_width(4); c.stroke(); c.set_dash([])
OFF = {"SHRINE": (0, -26), "B3": (34, 10), "U2": (-30, -24), "IC3": (34, -20), "U6": (-34, 0), "RB4": (-44, -22), "HC": (52, 14), "RB5": (0, -30), "IC1": (0, 26), "U5": (32, 0), "U4": (34, 0), "IC2": (34, 18), "X1": (0, 26), "U7": (30, 18), "RB7": (-30, 18), "U3": (-30, 18)}
for k, (X, Y) in JPOS.items():
    c.new_sub_path(); c.arc(X, Y, 5, 0, 2 * math.pi); c.set_source_rgb(1, 1, 1); c.fill()
    ox, oy = OFF.get(k, (0, -24))
    if k in BUILT and k not in ("B3", "B4"): boxlabel(X + ox, Y + oy, k, 20, bgc=(0.08, 0.35, 0.16), border=(0.5, 1, 0.6))
    elif k in PENDING: boxlabel(X + ox, Y + oy, k, 20, bgc=(0.45, 0.24, 0.02), border=(1, 0.7, 0.3))
    elif k in NOTNEEDED: boxlabel(X + ox, Y + oy, k, 20, bgc=(0.25, 0.25, 0.28), border=(0.6, 0.6, 0.65), fg=(0.75, 0.75, 0.8))
    else: boxlabel(X + ox, Y + oy, k, 20)

# ---------------------------------------------------------------- checkpoints
CP = [("1", "RB4", -1029, -3048), ("2", "RB5", 3167, -2771), ("3", "HC", 4053, -2723), ("4", "hc_start", 4012, -2883),
      ("5", "RB1", -4433, -792), ("6", "RB6", -2676, -792), ("7", "U1", 1979, -491), ("8", "U6", 3578, 792),
      ("9", "RB2", -3167, 1108), ("10", "RB3", -950, 1108), ("11", "RB7", -950, 3088), ("12", "X1", 238, 3167),
      ("13", "J1", -2138, -3048), ("14", "kagero", 1397, -2731), ("15", "K1", 2652, -3578), ("16", "marketplace", -577, -871)]
for n, nm, x, z in CP:
    X, Y = px(x, z); X += 22; Y += 22
    c.new_sub_path(); c.arc(X, Y, 19, 0, 2 * math.pi); c.set_source_rgb(0.9, 0.12, 0.2); c.fill_preserve(); c.set_source_rgb(1, 1, 1); c.set_line_width(3); c.stroke()
    text(X, Y, n, 18 if len(n) == 1 else 16, rgb=(1, 1, 1), outline=None)

# ---------------------------------------------------------------- title, north arrow, scale, legend
c.rectangle(0, 0, TW, 64); c.set_source_rgba(0.04, 0.05, 0.08, 0.95); c.fill()
text(24, 32, "CAR GAME MAP v4.12 · M2b2 (19 Dec) · navigation map for playtesting", 30, anchor="l", outline=None)
text(TW - 24, 32, "Grid squares = 950 studs · A–J west→east, 1–10 north→south", 20, anchor="r", outline=None, rgb=(0.8, 0.83, 0.9))
ax, ay = W - 80, 150
c.move_to(ax, ay - 46); c.line_to(ax + 20, ay + 14); c.line_to(ax, ay + 2); c.line_to(ax - 20, ay + 14); c.close_path()
c.set_source_rgb(1, 1, 1); c.fill(); text(ax, ay + 36, "N", 26)
sx, sy = W - 360, H - 60
c.rectangle(sx, sy, 1000 * S, 10); c.set_source_rgb(1, 1, 1); c.fill(); text(sx + 500 * S, sy - 18, "1,000 studs", 18, rgb=(1, 1, 1))

LG = [("road", (0.30, 0.33, 0.40), "Highway (80)"), ("road", (0.88, 0.55, 0.22), "Mountain road / pass / skyline / exit"),
      ("road", (0.96, 0.72, 0.18), "Elevated ring / ramp"), ("road", (0.80, 0.82, 0.86), "Arterial / street"),
      ("road", (0.70, 0.62, 0.86), "Alley (28)"), ("road", (0.35, 0.78, 0.45), "Race circuit"),
      ("bridge", None, "Bridge (white edge)"), ("tunnel", (0.62, 0.45, 0.95), "Tunnel (dashed)"),
      ("box", None, "Junction sign (as in game)"), ("built", None, "Junction built (M2a/M2b)"),
      ("pend", None, "Coming in M2c (orange ring)"), ("ring", None, "Roundabout (to scale)"), ("under", None, "Covered underpass 200 studs"), ("cp", None, "Test checkpoint (see guide)"),
      ("plot", None, "Dealership plot D01–D25"), ("home", None, "Home spawns R1–R7 (5 each)"),
      ("stub", None, "Barrier: road opens in M3"), ("turn", None, "Turnaround (cul-de-sac)"), ("flag", None, "Race start")]
lx, ly, lw, lh = W + 20, 84, PW - 40, 34 * len(LG) + 50
c.rectangle(lx, ly, lw, lh); c.set_source_rgba(0.04, 0.05, 0.08, 0.86); c.fill()
text(lx + 18, ly + 26, "LEGEND", 20, anchor="l", outline=None)
for i, (kind, rgb, s_) in enumerate(LG):
    y = ly + 62 + i * 34; x0 = lx + 20
    if kind == "road": c.move_to(x0, y); c.line_to(x0 + 50, y); c.set_source_rgb(*rgb); c.set_line_width(10); c.stroke()
    elif kind == "bridge":
        c.move_to(x0, y); c.line_to(x0 + 50, y); c.set_source_rgb(1, 1, 1); c.set_line_width(16); c.stroke()
        c.move_to(x0, y); c.line_to(x0 + 50, y); c.set_source_rgb(0.80, 0.82, 0.86); c.set_line_width(9); c.stroke()
    elif kind == "tunnel":
        c.set_dash([10, 7]); c.move_to(x0, y); c.line_to(x0 + 50, y); c.set_source_rgb(*rgb); c.set_line_width(7); c.stroke(); c.set_dash([])
    elif kind == "box": boxlabel(x0 + 25, y, "RB3", 16)
    elif kind == "built": boxlabel(x0 + 25, y, "RB5", 16, bgc=(0.08, 0.35, 0.16), border=(0.5, 1, 0.6))
    elif kind == "pend": boxlabel(x0 + 25, y, "IC1", 16, bgc=(0.45, 0.24, 0.02), border=(1, 0.7, 0.3))
    elif kind == "ring":
        c.new_sub_path(); c.arc(x0 + 25, y, 11, 0, 2 * math.pi); c.set_source_rgb(0.15, 0.15, 0.17); c.set_line_width(6); c.stroke()
        c.new_sub_path(); c.arc(x0 + 25, y, 7, 0, 2 * math.pi); c.set_source_rgb(0.35, 0.75, 0.4); c.fill()
    elif kind == "under": c.rectangle(x0 + 8, y - 7, 34, 14); c.set_source_rgb(0.35, 0.35, 0.4); c.fill_preserve(); c.set_source_rgb(1, 1, 1); c.set_line_width(2); c.stroke()
    elif kind == "cp":
        c.new_sub_path(); c.arc(x0 + 25, y, 13, 0, 2 * math.pi); c.set_source_rgb(0.9, 0.12, 0.2); c.fill(); text(x0 + 25, y, "7", 15, outline=None)
    elif kind == "plot": c.rectangle(x0 + 16, y - 9, 18, 18); c.set_source_rgb(0.55, 0.36, 0.95); c.fill()
    elif kind == "home": c.new_sub_path(); c.arc(x0 + 25, y, 12, 0, 2 * math.pi); c.set_source_rgb(1, 0.85, 0.2); c.fill(); text(x0 + 25, y, "R1", 11, rgb=(0.2, 0.14, 0), outline=None)
    elif kind == "stub": c.rectangle(x0 + 14, y - 4, 22, 8); c.set_source_rgb(0.95, 0.25, 0.2); c.fill()
    elif kind == "turn": c.new_sub_path(); c.arc(x0 + 25, y, 7, 0, 2 * math.pi); c.set_source_rgb(1, 1, 1); c.fill()
    elif kind == "flag":
        for a_ in range(3):
            for b_ in range(2):
                c.rectangle(x0 + 18 + a_ * 6, y - 6 + b_ * 6, 6, 6); c.set_source_rgb(*(((0, 0, 0) if (a_ + b_) % 2 else (1, 1, 1)))); c.fill()
    text(x0 + 70, y, s_, 18, anchor="l", outline=None, rgb=(0.92, 0.93, 0.96), bold=False)


# ---------------------------------------------------------------- junction descriptions for the guide
def cell(x, z): return f"{'ABCDEFGHIJ'[min(9, int((x + 4750) // 950))]}{min(10, int((z + 4750) // 950) + 1)}"
desc = {}
for k, v in J.items():
    names = []
    for r in D["roads"]:
        p = np.array(r["points"]); d_ = np.hypot(p[:, 0] - v[0], p[:, 2] - v[2]).min()
        nm = re.sub(r" Bridge$", "", r["name"]) if r["mode"] != "bridge" else r["name"]
        if d_ < r["width"] / 2 + 45 and nm not in names: names.append(nm)
    desc[k] = (cell(v[0], v[2]), round(v[1]), names[:3] or ["Docks Road (north end), next to Minato Link"])

# ---------------------------------------------------------------- side panel: junction index + checkpoints
WHAT = {"1": "RB4: Kagero Pass through, Market St in", "2": "RB5 torii: all arms, rails on the cliff side",
        "3": "HC: Hakuren Rd both ways, turn up the climb", "4": "Hill climb start: jolt where flat meets climb",
        "5": "RB1: Nagamichi through, Hanazono Rd in", "6": "RB6: in from R1 Access (now further east)",
        "7": "U1 Kirigaoka Gate: 200-stud underpass", "8": "U6 Dockside: underpass, barrier after",
        "9": "RB2: one lap, all arms", "10": "RB3 (280 wide): one lap, all arms", "11": "RB7: one lap, all arms",
        "12": "X1 Yotsukado: turn every way", "13": "J1: slope joints (were stepped)",
        "14": "Kagero Pass: rails both sides, smooth", "15": "K1 hairpin: rails, no lips", "16": "Marketplace: drive in, park"}
y0 = ly + lh + 30
text(W + 20, y0, "M2 TEST CHECKPOINTS (red circles)", 22, anchor="l", outline=None, rgb=(1, 0.75, 0.75))
for i, (n, nm, x, z) in enumerate(CP):
    y = y0 + 34 + i * 27
    text(W + 24, y, f"{n}", 17, anchor="l", outline=None, rgb=(1, 0.55, 0.55))
    text(W + 62, y, cell(x, z), 17, anchor="l", outline=None, rgb=(0.75, 0.8, 0.9))
    text(W + 112, y, WHAT[n], 17, anchor="l", outline=None, rgb=(0.92, 0.93, 0.96), bold=False)
y1 = y0 + 34 + len(CP) * 27 + 26
text(W + 20, y1, "JUNCTION SIGNS (as shown in game)", 22, anchor="l", outline=None, rgb=(1, 1, 1))
keys = sorted(desc, key=lambda k: (re.sub(r"\d", "", k), int(re.sub(r"\D", "", k) or 0)))
for i, k in enumerate(keys):
    g, h, names = desc[k]
    y = y1 + 34 + i * 25
    boxlabel(W + 58, y, k, 15)
    text(W + 104, y, g, 16, anchor="l", outline=None, rgb=(0.75, 0.8, 0.9))
    text(W + 152, y, " × ".join(names)[:80], 15, anchor="l", outline=None, rgb=(0.9, 0.91, 0.94), bold=False)
surf.write_to_png("out/navmap.png")
json.dump(dict(junctions=desc, checkpoints=[(n, nm, cell(x, z)) for n, nm, x, z in CP]), open("out/navmap_index.json", "w"), indent=1)
print("ok")

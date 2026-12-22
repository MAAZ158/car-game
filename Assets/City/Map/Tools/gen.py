"""Generate the Car Game map data pack from the approved plan pages.

Plan coords: 1 unit = 10 studs, map 1200 x 1200 units.
Studio: X = x*SCALE - HALF, Z = y*SCALE - HALF (north = -Z), Y = height in studs. Map 9,500 x 9,500.
Heightmap: 3000 x 3000 px (1 px = 4 studs, Roblox importer scale).
"""
import json, math, os
import numpy as np
import cv2
from scipy.interpolate import RBFInterpolator
from scipy.ndimage import gaussian_filter1d
from svgpathtools import parse_path

OUT = "/home/claude/mapgen/out"
os.makedirs(OUT, exist_ok=True)
MAP = 9500.0; SCALE = MAP / 1200.0; HALF = MAP / 2   # studs per plan unit
HS = MAP / 12000.0          # height scale vs the 12k design
def hs(h): return h if h <= 40 else 40 + (h - 40) * HS
RES = int(MAP / 4)          # heightmap px (1 px = 4 studs)
PX = RES / 1200.0          # px per plan unit (2.5)
Y_MIN, Y_MAX = -40.0, 960.0
SAMPLE = 16.0 / SCALE      # plan units between road samples (16 studs)

def r3(v): return round(float(v), 1)

def to_studs(x, y):
    return x * SCALE - HALF, y * SCALE - HALF

# ---------------------------------------------------------------- terrain
ctrl = [
    # north ridge + skyline flank
    (0,0,650),(100,40,700),(200,30,760),(300,40,720),(400,50,640),(480,110,450),
    (560,40,720),(650,40,780),(760,40,740),(860,60,720),(0,80,600),
    (935,148,700),(850,112,680),(760,90,650),(660,96,620),(600,88,620),(395,104,600),
    (300,110,520),(200,102,420),(118,128,330),(60,150,250),
    # pass line
    (330,215,170),(400,215,230),(470,215,290),(580,222,380),(700,226,340),(830,232,360),
    (905,240,320),(1000,250,300),
    # east
    (1160,262,240),(1160,400,110),(1160,620,18),(1200,300,240),(1200,500,60),
    # bamboo / R7
    (480,330,150),(600,330,170),(700,300,250),(480,420,60),(620,410,70),(430,385,95),(780,280,260),
    # shrine + west
    (330,195,175),(135,178,170),(40,165,150),(40,330,120),(40,500,80),(40,740,40),(40,940,20),
    (40,1060,12),(0,400,120),(0,700,50),(0,950,20),
    # Hanazono / farmland / west
    (262,315,55),(150,250,95),(200,420,55),(320,470,50),(120,600,60),(300,600,40),
    (200,740,35),(130,850,30),(250,900,28),(150,970,14),(250,980,14),
    # city
    (480,845,18),(560,800,18),(850,740,15),(700,600,18),(1000,900,12),(550,450,55),
    (560,575,25),(480,560,30),(420,500,42),(640,700,18),
    # Kirigaoka (hillside) + Hanamori II
    (920,290,200),(800,300,170),(1050,300,210),(920,400,110),(920,510,45),(780,500,45),
    (1130,300,240),(1130,450,120),(1130,600,30),
    # docks / south / coast
    (1078,700,8),(1078,900,8),(600,1000,20),(800,1050,15),(1000,1000,18),(1150,1100,12),
    (420,1105,10),(800,1105,10),(1160,1105,10),(250,1060,12),(1200,1200,8),(600,1200,6),
    (1200,960,6),(950,1180,8),
]
cp = np.array([(x, y) for x, y, h in ctrl], float)
ch = np.array([hs(h) for x, y, h in ctrl], float)
rbf = RBFInterpolator(cp, ch, kernel="thin_plate_spline", smoothing=2.0)

N0 = 600  # coarse eval grid then upsample
gy, gx = np.mgrid[0:N0, 0:N0]
pts = np.c_[(gx.ravel() + 0.5) * 1200 / N0, (gy.ravel() + 0.5) * 1200 / N0]
H0 = np.concatenate([rbf(pts[i:i + 60000]) for i in range(0, len(pts), 60000)]).reshape(N0, N0)
H = cv2.resize(H0.astype(np.float32), (RES, RES), interpolation=cv2.INTER_CUBIC)

yy, xx = np.mgrid[0:RES, 0:RES].astype(np.float32)
ux, uy = (xx + 0.5) / PX, (yy + 0.5) / PX  # plan units per pixel

# fractal noise for mountains
rng = np.random.default_rng(7)
def fractal(octaves):
    n = np.zeros((RES, RES), np.float32)
    for size, amp in octaves:
        r = rng.standard_normal((size, size)).astype(np.float32)
        n += amp * cv2.resize(r, (RES, RES), interpolation=cv2.INTER_CUBIC)
    return n
noise = fractal([(12, 1.0), (30, 0.5), (80, 0.25), (200, 0.12)])
mtn_w = np.clip((260 - uy) / 120, 0, 1) * np.clip((960 - ux) / 160, 0, 1)
H += noise * 45 * HS * mtn_w

# Mount Hakuren cone
d = np.hypot(ux - 1035, uy - 40)
cone = np.where(d < 200, hs(1150) - (hs(1150) - hs(350)) * (d / 200) ** 1.1, hs(350) * np.exp(-((d - 200) / 60) ** 2))
cone = cone + noise * 30 * HS * np.clip((cone - hs(360)) / 200, 0, 1) * np.clip((hs(1100) - cone) / 150, 0, 1)
H = np.maximum(H, cone.astype(np.float32))

def poly_from_d(dstr, n=400):
    p = parse_path(dstr)
    t = np.linspace(0, 1, n)
    return np.array([[p.point(tt).real, p.point(tt).imag] for tt in t])

def fill(mask, poly):
    cv2.fillPoly(mask, [np.round(poly * PX).astype(np.int32)], 1)

# masks
ocean = np.zeros((RES, RES), np.uint8)
fill(ocean, poly_from_d("M0,1135 Q220,1145 380,1185 Q430,1198 470,1200 L0,1200 Z"))
beach = np.zeros_like(ocean)
fill(beach, poly_from_d("M0,1088 Q250,1100 410,1140 Q540,1160 760,1168 L800,1200 L0,1200 Z"))
bay = np.zeros_like(ocean)
cv2.rectangle(bay, (int(1100 * PX), int(620 * PX)), (RES, int(940 * PX)), 1, -1)
lake1 = np.zeros_like(ocean)
cv2.ellipse(lake1, (int(262 * PX), int(315 * PX)), (int(70 * PX), int(45 * PX)), 0, 0, 360, 1, -1)
lake2 = np.zeros_like(ocean)
cv2.ellipse(lake2, (int(480 * PX), int(110 * PX)), (int(62 * PX), int(46 * PX)), 0, 0, 360, 1, -1)
river = np.zeros_like(ocean)
rp = poly_from_d("M66,150 C68,154 69,156 70,158 C90,205 150,212 180,250 S220,292 242,302", 200)
cv2.polylines(river, [np.round(rp * PX).astype(np.int32)], False, 1, int(8 * PX))

# beach + sea shaping
bdist = cv2.distanceTransform((1 - ocean).astype(np.uint8), cv2.DIST_L2, 5) / PX  # units from sea
H = np.where(beach & (1 - ocean), np.minimum(H, 1 + bdist * 0.35), H)
H = np.where(ocean, -30.0, H)
H = np.where(bay, -30.0, H)
# lakes and river: water surface heights
H = np.where(lake1, hs(42.0), H)
H = np.where(lake2, hs(450.0), H)
H_pre_river = H.copy()
H = np.where(river, cv2.GaussianBlur(H_pre_river, (0, 0), 8) - 18, H)  # v4.5: deeper channel, bridges clear it
# v4.5: the river starts at a waterfall in the western range: plunge pool + crescent cliff behind it
WF_C = (66.0, 147.0)
pool = np.zeros_like(ocean); cv2.ellipse(pool, (int(WF_C[0] * PX), int(WF_C[1] * PX)), (int(7 * PX), int(5 * PX)), 0, 0, 360, 1, -1)
WF_POOL = float(H[int(160 * PX), int(70 * PX)]) + 3.0  # just above the river where it leaves the pool
H = np.where(pool, WF_POOL, H)
river |= pool
cliff = np.zeros_like(ocean); cv2.ellipse(cliff, (int(WF_C[0] * PX), int(WF_C[1] * PX)), (int(13 * PX), int(10 * PX)), 0, 180, 360, 1, -1)
cliff = (cliff == 1) & (pool == 0)
WF_TOP = WF_POOL + 75.0
H = np.where(cliff, np.maximum(H, WF_TOP), H)
# v4.10: a mountain spring feeds Ryusei Falls. Spring pool high in the western range, then a narrow stream
# tumbling down to the cliff lip. Bed = 5 below the ground, never rising downstream, ending just under the lip.
SPRING_C = (40.0, 88.0)
SP = poly_from_d("M40,88 C44,100 50,112 56,124 S63,136 66,141", 300)
spring = np.zeros_like(ocean); cv2.ellipse(spring, (int(SPRING_C[0] * PX), int(SPRING_C[1] * PX)), (int(3 * PX), int(2.2 * PX)), 0, 0, 360, 1, -1)
SPRING_Y = float(H[int(SPRING_C[1] * PX), int(SPRING_C[0] * PX)]) - 4.0
H = np.where(spring, SPRING_Y, H)
bed = []; lo = SPRING_Y
for x_, y_ in SP:
    lo = min(lo, float(H[int(y_ * PX), int(x_ * PX)]) - 5.0); bed.append(lo)
bed[-1] = min(bed[-1], WF_TOP - 2.0)
BED = np.full_like(H, np.inf, dtype=np.float32); stream = np.zeros_like(ocean)
for (x_, y_), b_ in zip(SP, bed):
    m_ = np.zeros_like(ocean); cv2.circle(m_, (int(x_ * PX), int(y_ * PX)), 2, 1, -1)
    BED = np.where(m_ == 1, np.minimum(BED, b_), BED); stream |= m_
H = np.where(stream == 1, np.minimum(H, BED), H)
river |= stream | spring
STREAM_PTS = [(float(x_), float(y_), float(b_)) for (x_, y_), b_ in list(zip(SP, bed))[::10]] + [(float(SP[-1][0]), float(SP[-1][1]), float(bed[-1]))]
# lake rims slightly above water
for m, lvl in ((lake1, hs(42.0)), (lake2, hs(450.0))):
    dd = cv2.distanceTransform((1 - m).astype(np.uint8), cv2.DIST_L2, 5)
    rim = (dd > 0) & (dd < 12)
    H = np.where(rim, np.maximum(H, lvl + 3), H)
H = cv2.GaussianBlur(H, (0, 0), 1.2)
H = np.where(ocean | bay, -30.0, H)
H = np.where(lake1, hs(42.0), H)
H = np.where(lake2, hs(450.0), H)
# v4.20: Kirigaoka (Yanaka). Hillside reshaped so no ground slope in the district exceeds KG_SLOPE, before any road is laid.
KG_SLOPE = 0.11
def _regrade(H, rect, slope, fade):
    x0, y0, x1, y1 = [int(round(v * PX)) for v in rect]
    X0, Y0, X1, Y1 = x0 - fade, y0 - fade, x1 + fade, y1 + fade
    A = H[Y0:Y1, X0:X1].astype(np.float32)
    step = slope * 4.0
    k = np.array([[1.4142, 1, 1.4142], [1, 0, 1], [1.4142, 1, 1.4142]], np.float32) * step
    def envelope(F):  # largest step-Lipschitz surface below F
        F = F.copy()
        for _ in range(2000):
            P = np.pad(F, 1, mode="edge"); G = F
            for di in range(3):
                for dj in range(3):
                    if di == 1 and dj == 1: continue
                    G = np.minimum(G, P[di:di + F.shape[0], dj:dj + F.shape[1]] + k[di, dj])
            if np.abs(G - F).max() < 0.01: return G
            F = G
        return F
    L = (envelope(A) - envelope(-A)) / 2.0
    yy_, xx_ = np.mgrid[Y0:Y1, X0:X1]
    dd = np.hypot(np.maximum(np.maximum(x0 - xx_, xx_ - x1), 0), np.maximum(np.maximum(y0 - yy_, yy_ - y1), 0))
    w = np.clip(1 - dd / fade, 0, 1); w = w * w * (3 - 2 * w)
    H = H.copy(); H[Y0:Y1, X0:X1] = A * (1 - w) + L * w
    return H
H = _regrade(H, (770, 275, 1070, 515), KG_SLOPE, 40).astype(H.dtype)
TERRAIN_RAW = H.copy()

def terrain_at(x, y, T=None):
    T = TERRAIN_RAW if T is None else T
    i = int(np.clip(y * PX, 0, RES - 1)); j = int(np.clip(x * PX, 0, RES - 1))
    return float(T[i, j])

# ---------------------------------------------------------------- roads
ROADS = []
def road(id_, name, cls, mode, d=None, pts=None, width=None, lanes=4, grade=None):
    W = {"highway": 80, "pass": 64, "skyline": 64, "arterial": 64, "connector": 64, "elevated": 70,
         "local": 48, "exit": 36, "hillclimb": 36, "circuit": 64, "alley": 28, "ramp": 36}[cls] if width is None else width
    G = {"highway": .06, "pass": .08, "skyline": .10, "arterial": .06, "connector": .08, "elevated": .085,
         "local": .10, "exit": .12, "hillclimb": .14, "circuit": .08, "alley": .12, "ramp": .06}[cls]
    if W <= 48: lanes = 2
    ROADS.append(dict(id=id_, name=name, cls=cls, mode=mode, d=d, pts=pts, width=W, lanes=lanes, max_grade=G if grade is None else grade))

RING = "M678,538 L1022,538 A30,30 0 0 1 1052,568 L1052,912 A30,30 0 0 1 1022,942 L678,942 A30,30 0 0 1 648,912 L648,568 A30,30 0 0 1 678,538 Z"
# trunk first (order matters: later roads pin to earlier ones)
road("sakura_coast", "Sakura Coast Highway", "highway", "ground", "M40,1060 L280,1060 Q340,1062 380,1090 L420,1105 L1160,1105")
road("nagamichi", "Nagamichi Highway", "highway", "ground", "M40,165 C46,205 54,225 52,250 S44,300 40,330 S30,390 30,420 S36,480 40,500 S50,550 50,580 S44,640 40,665 S36,715 40,740 S46,800 40,825 S34,900 36,940 S40,1030 40,1060")
road("east_hwy_s", "East Highway (south)", "highway", "ground", "M1160,1105 C1176,1040 1146,980 1160,940")
road("east_hwy_n", "East Highway (north)", "highway", "ground", "M1160,620 C1174,540 1146,470 1160,400 S1174,300 1160,262")
road("kaiko_bridge", "Kaiko Suspension Bridge", "highway", "bridge", "M1160,940 L1160,620")
road("kagero_pass", "Kagero Pass", "pass", "ground", "M330,215 C380,240 420,200 470,215 S540,250 580,222 S660,182 700,226 S780,262 830,232 S875,205 905,240 S965,256 1000,250")
road("shrine_rd", "Shrine Road", "arterial", "ground", "M40,165 Q180,180 330,215")
road("skyline_mid", "Kumogiri Skyline", "skyline", "ground", "M935,148 C905,160 880,140 850,112 S790,80 760,90 S690,112 660,96 S620,84 600,88 S572,98 565,104")
road("skyline_w", "Kumogiri Skyline (west)", "skyline", "ground", "M395,104 C370,96 335,88 300,110 S240,128 200,102")
road("ridge_link", "Ridge Circuit Link", "local", "ground", "M625,87 C624,94 626,100 625,108")
road("ridge_circuit", "Ridge Circuit", "local", "ground", "M625,108 A60,34 0 1 1 625,176 A60,34 0 1 1 625,108 Z")
road("hakuren_rd", "Hakuren Road", "pass", "ground", "M1000,250 C1030,285 1075,292 1100,268 S1128,232 1160,262")
road("kumo_bridge", "Kumo Bridge", "skyline", "bridge", "M565,104 L395,104")
# switchback roads (generated later): skyline summit descent, skyline shrine descent, hill climb, K exits
SWITCH = [
    ("skyline_summit", "Kumogiri Skyline (summit descent)", "skyline", (1030, 108), (935, 148), +1, 60),
    ("skyline_shrine", "Kumogiri Skyline (shrine descent)", "skyline", (200, 102), (135, 178), +1),
    ("hill_climb", "Hakuren hill climb", "hillclimb", (1112, 256), (1030, 108), +1, 60),
    ("k1", "Skyline exit K1", "exit", (935, 148), (905, 240), -1),
    ("k2", "Skyline exit K2", "exit", (760, 90), (778, 252), -1),
    ("k4", "Skyline exit K4", "exit", (395, 104), (423, 213.8), +1),  # v4.8: end ON kagero_pass (was 62 studs short)
]
road("central_ave", "Central Avenue", "arterial", "ground", "M40,740 C120,725 160,752 200,740 S300,725 340,742 S430,752 480,740 S580,728 648,740 L670,740")  # v4.14: on under the ring to the IC2 ramps
road("market_st", "Market Street", "connector", "ground", d= "M470,215 C478,260 488,300 480,330 S470,420 476,500 S488,540 480,560 S472,580 480,598 S490,700 480,740 S470,800 478,850 S490,930 480,990 S472,1060 480,1105 L480,1150")  # v4.14: on over the Coast Hwy (U3) to the beach
road("hanazono_rd", "Hanazono Road", "arterial", "ground", "M40,500 C100,488 150,512 200,500 S240,492 262,500 S310,508 330,490 Q345,475 345,450")
road("farm_rd", "Farm Road", "arterial", "ground", "M200,500 C210,540 192,575 200,598 S210,700 200,740 S190,800 200,845 S210,930 200,1000 S196,1040 200,1060")
road("docks_rd", "Docks Road", "arterial", "ground", "M1078,566 C1086,640 1070,700 1078,800 S1086,920 1078,990 S1070,1060 1078,1105")
road("kirigaoka_e", "Kirigaoka East Link", "arterial", "ground", "M1070,300 C1100,292 1130,308 1160,300")
road("kirigaoka_w", "Kirigaoka West Link", "arterial", "ground", "M760,450 C780,444 800,456 820,450")
road("kirigaoka_gate", "Kirigaoka Gate (U1)", "arterial", "ground", "M850,515 C856,530 844,545 850,560")
road("farm_ug_appr", "Ginmon UG approach", "arterial", "ground", "M200,845 C215,842 228,847 240,845")
road("kurogane", "Kurogane Tunnel", "arterial", "tunnel", "M345,450 C460,440 620,462 760,450")
road("ginmon_ug", "Ginmon Underground", "arterial", "tunnel", "M240,845 L641,845")
road("south_tun_a", "South Tunnel A", "arterial", "tunnel", "M760,920 C768,990 752,1050 760,1105")
road("south_tun_b", "South Tunnel B", "arterial", "tunnel", "M990,920 C982,990 998,1050 990,1105")
road("bamboo_lane", "Bamboo Lane", "connector", "ground", "M480,330 C540,352 600,300 650,330 S720,352 770,320")
road("sakura_lane", "Sakura Lane", "connector", "ground", "M367,315 C390,316 410,296 430,282 S460,268 476,262")
road("drift_loop", "Drift Loop Road", "connector", "ground", "M200,598 C260,590 300,606 350,597 S430,590 480,598")
road("circuit_w", "Circuit Link West", "connector", "ground", "M480,575 L498,575")  # v4.8: no road through the circuit
road("circuit_rd", "Circuit Road (U5)", "connector", "ground", "M622,575 C632,582 640,600 648,620")
road("tekko_rd", "Tekko Road", "connector", "ground", "M200,1000 C260,990 300,1008 360,998 S440,985 480,990")
road("forest_rd", "Hanamori Forest Road", "connector", "ground", "M480,990 C540,1010 600,985 660,1000 S760,1020 820,1000 S920,985 960,1000 S1040,1012 1078,990")
road("hanamori_rd", "Hanamori Road", "connector", "ground", "M1160,450 C1130,440 1100,462 1070,450")
road("dockside", "Dockside Entry (U6)", "connector", "ground", "M1078,700 C1068,706 1060,694 1052,700")
road("ring_frontage", "Ring Frontage Road", "connector", "ground", "M640,600 C636,700 644,800 638,942 L630,1000")
road("beach_rd", "Beach Road (U7)", "connector", "ground", "M630,1000 C634,1040 626,1080 630,1105 L630,1150")
road("central_circuit", "Central Circuit", "circuit", "ground", "M498,575 A62,42 0 1 1 622,575 A62,42 0 1 1 498,575 Z")
road("lake_loop", "Lake Loop", "local", "ground", "M157,315 A105,75 0 1 1 367,315 A105,75 0 1 1 157,315 Z")
road("lake_link", "Lake Link", "local", "ground", "M262,390 C270,420 254,460 262,500")
road("torii_lane", "Torii Lane", "local", "ground", "M330,258 C324,240 306,220 291,206")
road("farm_lane_n", "Farm Lane North", "local", "ground", "M40,665 C120,655 200,676 305,664")
road("farm_lane_s", "Farm Lane South", "local", "ground", "M40,825 C110,834 210,815 305,826 L330,826")
road("farm_lane_x", "Farm Lane Cross", "local", "ground", "M130,625 C122,700 138,800 130,915")
road("r4_access", "R4 Access", "local", "ground", "M135,500 L135,566")
road("r7_access", "R7 Access", "local", "ground", "M473,385 C455,381 430,389 400,385")
road("r1_access", "R1 Access", "local", "ground", "M292,500 L292,527")
road("r1_loop", "R1 Loop", "local", "ground", "M248,550 A27,23 0 1 1 302,550 A27,23 0 1 1 248,550 Z")
road("r5_access", "R5 Access", "local", "ground", "M555,1035 L555,1105")
road("r6_access", "R6 Access", "local", "ground", "M1020,1036 L1020,1105")
road("drift_access", "Drift Car Park Access", "local", "ground", "M412,740 C418,728 406,716 412,706")
road("market_access", "Marketplace Access", "local", "ground", "M478,490 C500,494 515,486 535,490")

road("ring", "Elevated Ring", "elevated", "elevated", RING)
road("ring_cross", "Ring Cross", "elevated", "elevated", "M850.00,538.00 C853.49,591.20 852.41,651.62 850.75,712.97")  # v4.19: split at the Scramble Ring (open sky over the square)
road("ring_cross_s", "Ring Cross South", "elevated", "elevated", "M849.25,767.03 C847.59,828.38 846.51,888.80 850.00,942.00")
SCR_RING_R = 27.03  # plan units: centreline radius 214 studs; drive 189-239, balcony 165-189 (inner edge)
road("scr_ring", "Scramble Ring", "elevated", "elevated", "M850,712.97 A27.03,27.03 0 1 1 850,767.03 A27.03,27.03 0 1 1 850,712.97 Z", width=50, lanes=3)
road("spur", "Elevated Spur (to IC1)", "elevated", "elevated", "M680,538 C660,420 690,320 700,228")
road("minato_link", "Minato Link", "elevated", "elevated", "M1052,580 C1072,579 1092,578 1110,577.6")  # v4.14: ends at the IC3 split
# ---- v4.14 (M2c): interchange and underpass ramps. Class "ramp": 36 wide, 2 lanes, 6 pct (IC1 8 pct).
road("ic1_ramp", "Kagero IC East Ramp", "ramp", "ground", "M696.71,254.15 L697.84,252.47 L699.14,250.93 L700.60,249.53 L702.20,248.29 L703.92,247.23 L705.74,246.37 L707.65,245.70 L709.62,245.23 L711.62,244.98 L713.64,244.95 L715.66,245.13 L717.65,245.48 L719.64,245.83 L721.63,246.18 L722.13,245.19", grade=.08)
road("ic3_n", "Minato IC North Ramp", "ramp", "elevated", "M1109.95,575.33 L1111.96,575.12 L1113.95,574.75 L1115.90,574.23 L1117.80,573.55 L1119.65,572.72 L1121.42,571.75 L1123.17,570.74 L1124.92,569.73 L1126.67,568.72 L1128.42,567.71 L1130.17,566.70 L1131.92,565.69 L1133.67,564.68 L1135.42,563.67 L1137.17,562.66 L1138.92,561.65 L1140.67,560.64 L1142.42,559.62 L1144.17,558.61 L1145.92,557.60 L1147.67,556.59 L1149.42,555.58 L1151.17,554.57 L1152.92,553.56 L1154.67,552.55 L1156.42,551.54 L1158.17,550.53 L1159.92,549.52 L1161.67,548.51 L1163.43,547.50 L1163.37,547.25")
road("ic3_s", "Minato IC South Ramp", "ramp", "elevated", "M1110.05,579.87 L1112.07,579.99 L1114.07,580.27 L1116.04,580.70 L1117.98,581.30 L1119.85,582.04 L1121.67,582.94 L1123.42,583.95 L1125.17,584.96 L1126.92,585.97 L1128.67,586.98 L1130.42,587.99 L1132.17,589.00 L1133.92,590.01 L1135.67,591.02 L1137.42,592.03 L1139.17,593.04 L1140.92,594.05 L1142.67,595.06 L1144.42,596.07 L1146.17,597.08 L1147.92,598.09 L1149.67,599.10 L1151.42,600.11 L1153.17,601.13 L1154.92,602.14 L1156.67,603.15 L1158.42,604.16 L1160.17,605.17 L1161.92,606.18 L1162.05,605.96")
road("ic2_n", "Ring West IC North Ramp", "ramp", "elevated", "M655.7,740 L655.7,628 C655.7,612 648,606 648,592")
road("ic2_s", "Ring West IC South Ramp", "ramp", "elevated", "M655.7,740 L655.7,852 C655.7,868 648,874 648,888")
road("u3_nw", "Coast Underpass Ramp NW", "ramp", "ground", "M473.94,1065.98 C473,1078 463,1092 445,1094 C424,1095 406,1094 391,1094")
road("u3_ne", "Coast Underpass Ramp NE", "ramp", "ground", "M473.94,1065.98 C481,1078 497,1092 515,1094 C528,1096 534,1100 540,1105")
road("u3_sw", "Coast Underpass Ramp SW", "ramp", "ground", "M480,1145 C476,1133 465,1119 448,1117 C434,1115 428,1110 424,1105")
road("u3_se", "Coast Underpass Ramp SE", "ramp", "ground", "M480,1145 C484,1133 495,1119 512,1117 C530,1115 535,1110 540,1105")
# v4.3: City Street Plan v1 streets (side streets = local 48, escape alleys = alley 28). Not in the OSM zones.
CITY_STREETS = [
    ("kita_1", "Kita Street 1", "local", "M345,470 C380,476 420,466 476,472"),
    ("kita_2", "Kita Street 2", "local", "M345,520 C400,516 440,528 478,522"),
    ("kita_3", "Kita Cross Street", "local", "M410,465 C414,500 404,540 412,598"),
    ("kita_r1", "Kita–R1 Street", "local", "M320,555 C360,548 380,562 410,555"),
    ("midtown_1", "Midtown Street 1", "local", "M482,665 C540,655 590,675 640,668"),
    ("midtown_2", "Midtown Street 2", "local", "M580,793 C600,797 620,802 640,800"),
    ("midtown_3", "Midtown Street 3", "local", "M581,898 C600,904 620,902 640,900"),  # v4.16: west part removed (it ran beside Ginmon Back, which is now 64 wide)
    ("midtown_n1", "Midtown Avenue West", "local", "M560,622 C566,720 552,820 560,955 L560,1000"),
    ("midtown_n2", "Midtown Avenue East", "local", "M600,668 C606,740 596,860 604,955"),
    ("ginmon_dori", "Ginmon Dori", "local", "M380,795 C430,789 470,800 580,793"),
    ("ginmon_back", "Ginmon Back Street", "local", "M380,895 C430,903 520,889 580,897"),
    ("ginmon_x1", "Ginmon Cross West", "local", "M410,770 C406,820 414,870 410,920"),
    ("nishi_1", "Nishi Street", "local", "M330,612 C326,700 336,800 330,995"),
    ("nishi_2", "Nishi–Ginmon Street", "local", "M305,790 C330,786 355,798 380,795"),
    ("nishi_3", "Nishi South Street", "local", "M305,930 C340,925 380,938 430,930 S470,926 480,930"),
    ("drift_lane", "Drift Lane", "local", "M355,655 C390,651 430,659 470,655"),
    ("alley_m1", "Midtown Alley 1", "alley", "M575,700 L590,702 L592,735 L620,736 L622,760"),
    ("alley_n1", "Nishi Alley", "alley", "M332,760 L346,762 L347,800 L362,802"),
    ("alley_m2", "Midtown Alley 2", "alley", "M555,870 L585,872 L586,900"),
    ("alley_k1", "Kita Alley", "alley", "M405,530 L406,560 L440,562"),
    ("quay_rd", "Quay Road", "local", "M1078,592 C1090,596 1096,610 1096,640 C1098,720 1093,820 1096,900 C1096,930 1090,945 1078,948"),
    ("pier_1", "Pier 1", "local", "M1078,645 L1132,647"),
    ("pier_2", "Pier 2", "local", "M1078,715 L1132,717"),
    ("pier_3", "Pier 3", "local", "M1078,785 L1132,787"),
    ("pier_4", "Pier 4", "local", "M1078,855 L1132,857"),
    ("tekko_loop", "Tekko Yard Loop", "local", "M200,1003 L66,1003 Q56,1003 56,993 L56,943 Q56,933 66,933 L286,933 Q296,933 296,943 L296,990"),
    ("tekko_wgate", "Tekko West Gate", "local", "M44,970 C50,968 54,972 56,970"),
    ("tekko_mid", "Tekko Yard Road", "local", "M56,972 C90,968 140,976 196,971"),
    ("tekko_cross", "Tekko Yard Cross", "local", "M130,933 C128,960 132,985 130,1005"),
    ("tekko_park", "Truck Park Lane", "local", "M204,962 L296,962"),
]
# v4.5: Street Plan v2 — more streets in every district outside the OSM zones
CITY_STREETS += [
    ("hz_w1", "Hanazono West Lane", "local", "M40,300 C80,296 120,304 157,300"),
    ("hz_w2", "Hanazono Pond Lane", "local", "M40,400 C80,396 120,410 172,382"),
    ("hz_w3", "Hanazono West Street", "local", "M95,212 C100,280 90,350 98,452 L98,500"),
    ("hz_s1", "Hanazono South Street", "local", "M98,452 C150,446 220,456 300,450"),
    ("hz_e2", "Hanazono Garden Lane", "local", "M353,352 C400,362 440,348 480,358"),
    ("kn_1", "Kita North Street", "local", "M480,392 C540,386 600,398 660,390 S720,386 760,392"),
    ("th_1", "Tunnel Hill Street", "local", "M610,430 C650,426 700,434 760,430"),
    ("th_2", "Tunnel Hill Avenue", "local", "M640,392 C636,450 644,520 640,600"),
    ("hm_1", "Hanamori Lane", "local", "M480,1050 C600,1044 760,1058 900,1048 S1000,1044 1060,1050"),
    ("hm_2", "Hanamori Street 1", "local", "M820,1000 C826,1040 816,1070 822,1105"),
    ("hm_3", "Hanamori Street 2", "local", "M900,1000 C906,1040 896,1070 902,1105"),
    ("hm_4", "Hanamori Street 3", "local", "M1040,1000 C1046,1040 1036,1070 1042,1105"),
    ("hm_5", "Hanamori Street 4", "local", "M700,1000 C706,1040 696,1070 702,1105"),
    ("sf_1", "Sakura Forest Drive", "connector", "M660,1105 C672,1140 760,1160 880,1145 S980,1125 1000,1105"),  # v4.14: starts east of U7
    ("sf_2", "Kaiko View Road", "connector", "M1078,1105 C1090,1140 1120,1160 1150,1150"),
    ("h2_1", "Hanamori II Street", "local", "M1100,300 C1106,380 1096,460 1100,540"),
    ("h2_2", "Hanamori II Lane", "local", "M1070,520 C1100,516 1130,524 1160,520"),
    ("fm_1", "Farm Lane East", "local", "M245,620 C240,700 250,780 245,821"),
    ("fm_2", "Orchard Lane", "local", "M40,580 C120,574 160,586 200,580"),
]
# v4.16 (M3a): Ginmon from OpenStreetMap (Ginza, Tokyo, rotated 51 deg so its main avenue runs east-west; 3.57 studs/m along,
# 3.18 studs/m across so the real avenue spacing fits between Ginmon Dori and Ginmon Back). Every real street in the crop is kept
# (owner, 20 Dec); side streets are 28 wide: room for one car with space to spare. Names are original placeholders.
CITY_STREETS += [
    ("gm_suzu", "Suzu Lane", "alley", "M409.52,777.47 L559.20,777.47"),
    ("gm_kasumi", "Kasumi Street", "alley", "M409.14,821.18 L557.94,821.18"),
    ("gm_tsukimi", "Tsukimi Street", "alley", "M409.77,839.24 L557.68,839.24"),
    ("gm_hoshi", "Hoshi Street", "alley", "M410.40,855.28 L557.43,855.28"),
    ("gm_hotaru", "Hotaru Alley", "alley", "M410.91,873.35 L557.43,873.35"),
    ("gm_akane", "Akane Street", "alley", "M531.92,777.47 L531.92,894.44"),
]
STREET_WIDTH = {"ginmon_dori": 64, "ginmon_back": 64, "sb_scr_s": 48, "sb_scr_sw": 48}
# v4.17 (M3b): Shinbaya Core from OpenStreetMap (Shibuya, Tokyo, north up, 3.57 studs/m, 798 m square centred on the scramble
# crossing). Every real street in the crop kept (dual carriageways merged, pieces joined): avenues 64, main streets 48, side
# streets 28. A new Ring Inner Road runs round the box just inside the elevated ring and collects every street end and gate.
CITY_STREETS += [
    ("sb_ring", "Ring Inner Road", "local", "M678,560 L1022,560 A8,8 0 0 1 1030,568 L1030,912 A8,8 0 0 1 1022,920 L678,920 A8,8 0 0 1 670,912 L670,568 A8,8 0 0 1 678,560 Z"),
    ("sb_u5", "Circuit Link", "local", "M648,620 L670,620"),
    ("sb_u4", "Frontage Link", "local", "M640.5,845 L670,845"),
    ("sb_dock", "Dockside Link", "connector", "M1052,700 L1030,700"),
    ("sb_scr_s", "Scramble South", "local", "M850,740 L848.6,754 L848,766"),  # v4.19: runs on south; sb_031 (hugged the square) replaced by sb_scr_sw
    ("sb_scr_sw", "Scramble Southwest Link", "local", "M848,766 C844,767 839.5,767.6 835.4,767.9"),  # v4.18: the scramble's 4th arm (the data made it a T)
]
_SB_AVE = ["Hikari Avenue", "Kawabe Avenue", "Sumire Avenue", "Kaede Avenue", "Hagane Avenue", "Akatsuki Avenue", "Tsubasa Avenue", "Ginga Avenue", "Kohaku Avenue", "Raiden Avenue", "Shion Avenue", "Hayate Avenue", "Mizore Avenue"]
_SB_MAIN = ["Kitsune Slope", "Neon Street", "Tanuki Street", "Hotaru Slope", "Kagami Street", "Suzume Street", "Momiji Street", "Yuzu Street", "Sango Street", "Ibuki Street", "Hinode Street", "Kiku Street", "Fuji Street", "Nami Street", "Tsuki Street", "Kumo Street", "Sora Street", "Hana Street", "Kaze Street", "Mori Street", "Ishi Street", "Yuki Street", "Kawa Street", "Umi Street", "Hoshi Slope", "Tora Street", "Ryu Street", "Kame Street", "Tsuru Street", "Kani Street", "Ebi Street", "Tako Street", "Ika Street", "Saba Street", "Aji Street", "Tai Street"]
SB_SNAP = [(926.4, 737.7, 2.5, 927.0, 737.7), (860.35, 741.76, 1.0, 850.0, 740.0), (850.88, 740.86, 0.5, 850.0, 740.0)]  # v4.19: sb_006/007/037/046 meet at one point; sb_037 into the square centre
_sbd = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data_shinbaya.json")))
_na = _nm = _ns = 0
for _i, _d in enumerate(_sbd):
    _pl = [list(q) for q in _d["plan"]]
    for _e in (0, -1):  # v4.19: ends the builder had to join are snapped in the data
        for (_sx, _sy, _tol, _tx, _ty) in SB_SNAP:
            if abs(_pl[_e][0] - _sx) < _tol and abs(_pl[_e][1] - _sy) < _tol: _pl[_e] = [_tx, _ty]
    _path = "M" + " L".join(f"{x},{y}" for x, y in _pl)
    if _d["group"] == "ave": _nmx = _SB_AVE[_na % len(_SB_AVE)]; _na += 1; _cl = "local"
    elif _d["group"] == "main": _nmx = _SB_MAIN[_nm % len(_SB_MAIN)]; _nm += 1; _cl = "local"
    else: _ns += 1; _nmx = f"Shinbaya Lane {_ns}"; _cl = "alley"
    if _i in (11, 33, 31): continue  # v4.19: sb_031 hugged the square's south edge; v4.18: sb_011 doubled sb_008 and folded back; sb_033 lay inside a junction
    CITY_STREETS.append((f"sb_{_i:03d}", _nmx, _cl, _path))
    STREET_WIDTH[f"sb_{_i:03d}"] = _d["width"]  # v4.16: Ginmon's two avenues (class local: no rails in town)
# v4.20 (M3e): Kirigaoka from OpenStreetMap (Yanaka, Tokyo, 3.57 studs/m). Real streets and back lanes; names are placeholders.
_kgd = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data_kirigaoka.json")))
_KG_BIG = ["Ume Avenue", "Kirigaoka Avenue", "Tsubaki Avenue", "Fujimi Avenue", "Shirakaba Avenue", "Akebono Avenue"]
_KG_A = ["Cedar", "Lantern", "Plum", "Moss", "Heron", "Persimmon", "Camellia", "Bellflower", "Chestnut", "Willow", "Maple", "Swallow", "Ginkgo", "Iris", "Wisteria", "Bamboo", "Peony", "Cicada", "Firefly", "Quince"]
_KG_B = ["Lane", "Slope", "Walk", "Alley", "Steps Road", "Row", "Way"]
_kb = _ks = 0
_kgd["roads"].sort(key=lambda d_: ({"R": 0, "L": 1}.get(d_["kind"], 2), -d_["width"]))  # loop and links first: others pin to them
for _i, _d in enumerate(_kgd["roads"]):
    _path = "M" + " L".join(f"{x},{y}" for x, y in _d["plan"])
    if _d["width"] >= 36: _nmx = _KG_BIG[_kb % len(_KG_BIG)]; _kb += 1; _cl = "local"
    else: _nmx = f"{_KG_A[_ks % 20]} {_KG_B[(_ks // 20 + _ks) % 7]}"; _ks += 1; _cl = "alley"
    if _d["kind"] == "R": _nmx = "Kirigaoka Loop"
    CITY_STREETS.append((f"kg_{_i:03d}", _nmx, _cl, _path))
    STREET_WIDTH[f"kg_{_i:03d}"] = _d["width"]
for sid, sname, scls, sd in CITY_STREETS:
    road(sid, sname, scls, "ground", sd, width=STREET_WIDTH.get(sid))

# ---------------------------------------------------------------- sampling
def sample_path(dstr):
    p = parse_path(dstr)
    dense = []
    for seg in p:
        L = seg.length(error=1e-3)
        n = max(4, int(L / 0.4))
        for t in np.linspace(0, 1, n, endpoint=False):
            z = seg.point(t); dense.append((z.real, z.imag))
    z = p[-1].point(1.0); dense.append((z.real, z.imag))
    return resample(np.array(dense))

def resample(dense):
    seg = np.hypot(*np.diff(dense, axis=0).T)
    s = np.r_[0, np.cumsum(seg)]
    n = max(2, int(s[-1] / SAMPLE) + 1)
    si = np.linspace(0, s[-1], n)
    return np.c_[np.interp(si, s, dense[:, 0]), np.interp(si, s, dense[:, 1])]

def chaikin(P, it=4):
    for _ in range(it):
        Q = [P[0]]
        for a, b in zip(P[:-1], P[1:]):
            Q += [0.75 * a + 0.25 * b, 0.25 * a + 0.75 * b]
        Q.append(P[-1]); P = np.array(Q)
    return P

def fillet(V, R):
    """Round every interior corner of polyline V with radius R (shrunk only if segments are too short)."""
    out = [V[0]]
    for i in range(1, len(V) - 1):
        A, B, C = V[i - 1], V[i], V[i + 1]
        d1 = B - A; l1 = np.hypot(*d1); d2 = C - B; l2 = np.hypot(*d2)
        if l1 < 1e-6 or l2 < 1e-6: continue
        d1 /= l1; d2 /= l2
        th = np.arccos(np.clip(np.dot(d1, d2), -1, 1))
        if th < 1e-3: out.append(B); continue
        t = min(R * np.tan(th / 2), l1 / 2, l2 / 2); r = t / np.tan(th / 2)
        P1, P2 = B - d1 * t, B + d2 * t
        turn = np.sign(d1[0] * d2[1] - d1[1] * d2[0])
        nrm = np.array([-d1[1], d1[0]]) * turn; Cc = P1 + nrm * r
        a0 = np.arctan2(*(P1 - Cc)[::-1]); a1 = np.arctan2(*(P2 - Cc)[::-1])
        da = (a1 - a0 + np.pi) % (2 * np.pi) - np.pi
        for k in np.linspace(0, 1, 10):
            out.append(Cc + r * np.array([np.cos(a0 + da * k), np.sin(a0 + da * k)]))
    out.append(V[-1])
    return np.array(out)

def switchback(S, E, hp, amp, side, onesided=False, R=70.0 / SCALE, lead=160.0 / SCALE):
    """Legs across the slope, hairpins spread evenly down the axis; every corner rounded to R (70 studs)."""
    S, E = np.array(S, float), np.array(E, float)
    v = E - S; D = np.hypot(*v); u = v / D; n = np.array([-u[1], u[0]]) * side
    lo, hi = (0.0, 2 * amp) if onesided else (-amp, amp)
    free = D - 2 * lead - 2 * R; step = free / hp
    V = [S, S + u * lead]
    for i in range(hp):
        off = (hi, lo)[i % 2]
        b = lead + i * step + (step - 2 * R) / 2
        V += [S + u * b + n * off, S + u * (b + 2 * R) + n * off]
    V += [S + u * (D - lead), E]
    return resample(fillet(np.array(V), R))

def plen(P): return float(np.hypot(*np.diff(P, axis=0).T).sum())

# ---------------------------------------------------------------- profiles
done = []  # dicts with P (N,2), h (N,), mode

def near_existing(x, y, mode_self, endpoint, along=0.0):
    best = None
    for r in done:
        ok = False
        if r["mode"] == "ground" and mode_self == "ground": ok = True
        elif endpoint and mode_self in ("elevated", "bridge", "tunnel") and r["mode"] in ("ground", "elevated", "bridge"): ok = True
        elif endpoint and mode_self == "ground" and r["mode"] in ("ground", "bridge"): ok = True
        elif endpoint and mode_self == "ground" and r["mode"] == "elevated" and _CUR.get("cls") == "ramp": ok = True  # v4.14: IC1 ramp leaves the spur's side
        if not ok: continue
        dd = np.hypot(r["P"][:, 0] - x, r["P"][:, 1] - y)
        k = int(dd.argmin())
        lim = 30.0 if endpoint else 12.0
        if r["mode"] == "ground" and mode_self == "ground" and along <= (r.get("width", 0) / 2 + 4) * 1.3:
            lim = max(lim, r.get("width", 0) / 2 + 4)  # v4.3: flush across the whole junction mouth
        if dd[k] < (lim / SCALE) and (best is None or dd[k] < best[0]):
            best = (dd[k], r["h"][k])
    return None if best is None else best[1]

def grade_limit(h, pinned, g, ds, iters=200):
    h = h.copy(); lim = g * ds
    for _ in range(iters):
        for i in range(1, len(h)):
            if not pinned[i]: h[i] = np.clip(h[i], h[i - 1] - lim, h[i - 1] + lim)
        for i in range(len(h) - 2, -1, -1):
            if not pinned[i]: h[i] = np.clip(h[i], h[i + 1] - lim, h[i + 1] + lim)
    return h

# v4.12 (M2a review): roundabouts / T-junctions whose arms climb through them get a level platform.
# Every ground sample within R studs of the centre is pinned to the junction height; the road is re-graded outside.
# v4.13: platforms shrunk to the ring/box + 5 so the approaches can ease into them (owner: D2 bumps)
LEVEL_J = {"SCR": ((850.0, 740.0), 15.0, 150.0),  # v4.18: Shinbaya Scramble plaza (200 x 200, level)
           "RB4": ((470, 215), 219.1, 105.0), "RB5": ((1000, 250), 261.4, 115.0), "HC": ((1112, 256), 197.0, 66.0),
           "RB1": ((40, 500), 71.5, 105.0)}
def ease_vertical(h, pinned, g, ds, dg=0.02, iters=None):
    """v4.13: vertical curves, solved as an LP (HiGHS). Minimise total height change subject to:
    pins fixed; |grade change| <= dg per sample (16 studs); |grade| <= max(limit, existing max) * 1.06.
    Both inequalities carry penalised slack, so a tight spot between two pins still solves (as smoothly as it can)."""
    from scipy.optimize import linprog
    from scipy import sparse
    N = len(h); c2 = dg * ds
    lim = max(g, float(np.abs(np.diff(h)).max()) / ds) * 1.06 * ds
    # variables: h (N) | t (N) |h-h0| | s2 (N-2) curvature slack | s1 (N-1) grade slack
    nv = N + N + (N - 2) + (N - 1); o_t, o_s2, o_s1 = N, 2 * N, 3 * N - 2
    cost = np.zeros(nv); cost[o_t:o_t + N] = 1.0; cost[o_s2:o_s2 + N - 2] = 5000.0; cost[o_s1:o_s1 + N - 1] = 2000.0
    rows, cols, vals, ub = [], [], [], []
    r = 0
    def add(entries, b):
        nonlocal r
        for cidx, v in entries: rows.append(r); cols.append(cidx); vals.append(v)
        ub.append(b); r += 1
    for i in range(N):
        add([(i, 1), (o_t + i, -1)], h[i]); add([(i, -1), (o_t + i, -1)], -h[i])
    for i in range(1, N - 1):
        e = [(i - 1, 1), (i, -2), (i + 1, 1)]
        add(e + [(o_s2 + i - 1, -1)], c2); add([(k, -v) for k, v in e] + [(o_s2 + i - 1, -1)], c2)
    for i in range(N - 1):
        add([(i + 1, 1), (i, -1), (o_s1 + i, -1)], lim); add([(i + 1, -1), (i, 1), (o_s1 + i, -1)], lim)
    A = sparse.csr_matrix((vals, (rows, cols)), shape=(r, nv))
    bounds = [(float(h[i]), float(h[i])) if pinned[i] else (None, None) for i in range(N)] + [(0, None)] * (nv - N)
    res = linprog(cost, A_ub=A, b_ub=np.array(ub), bounds=bounds, method="highs")
    return res.x[:N] if res.status == 0 else h.copy()

def level_pins(P):
    pin = np.zeros(len(P), bool); val = np.zeros(len(P))
    for (cx, cy), y, R in LEVEL_J.values():
        d = np.hypot(P[:, 0] - cx, P[:, 1] - cy) * SCALE
        m = d < R; pin |= m; val[m] = y
    return pin, val

_CUR = {}
def profile(r):
    global _CUR
    _CUR = r
    P = r["P"]; N = len(P); ds = SAMPLE * SCALE
    raw = np.array([terrain_at(x, y) for x, y in P])
    if r["mode"] == "ground": raw = np.maximum(raw, 8.0)
    pinned = np.zeros(N, bool); pv = np.zeros(N)
    mode = r["mode"]
    for i, (x, y) in enumerate(P):
        endpoint = i in (0, N - 1)
        if mode != "ground" and not endpoint: continue
        v = near_existing(x, y, mode, endpoint, min(i, N - 1 - i) * SAMPLE * SCALE)
        if v is not None: pinned[i] = True; pv[i] = v
    if mode == "ground":
        h = gaussian_filter1d(raw, 6, mode="nearest") if N > 8 else raw.copy()
        h[pinned] = pv[pinned]
        lp, lv = level_pins(P); pinned |= lp; h[lp] = lv[lp]
        for key, dips in DIP.items():  # v4.14: grade separations at U3 (highway cut) and U7 (Beach Rd under)
            if r["id"] == key or r["id"].startswith(key + "_"):
                for dx, dy, depth, half in dips:
                    m = np.hypot(P[:, 0] - dx, P[:, 1] - dy) * SCALE < half
                    if m.any(): h[m] = float(np.median(h[m])) - depth; pinned |= m; pv[m] = h[m]
        if r["cls"] in ("exit", "hillclimb") or r["id"].startswith("skyline_s") :
            a = pv[0] if pinned[0] else raw[0]; b = pv[-1] if pinned[-1] else raw[-1]
            h = np.linspace(a, b, N); pinned[[0, -1]] = True; h[0], h[-1] = a, b
        if r["id"] == "ridge_circuit":
            # closed loop that follows the ground (v4.2): smoothed terrain, wrap-around, graded, seam tied
            h = gaussian_filter1d(raw, 10, mode="wrap"); h[pinned] = pv[pinned]
            h = grade_limit(h, pinned, r["max_grade"], ds)  # loop starts and ends at the ridge_link junction
        else:
            h = grade_limit(h, pinned, r["max_grade"], ds)
    elif mode == "bridge":
        a = pv[0] if pinned[0] else raw[0]; b = pv[-1] if pinned[-1] else raw[-1]
        if pinned[0] and not pinned[-1]: b = a  # pier: flat deck out over the water
        if pinned[-1] and not pinned[0]: a = b
        t = np.linspace(0, 1, N); h = a + (b - a) * t + {"kaiko_bridge": 30, "shrine_rd_br1": 8}.get(r["id"], 0) * np.sin(np.pi * t)
    elif mode == "tunnel":
        a = pv[0] if pinned[0] else raw[0]; b = pv[-1] if pinned[-1] else raw[-1]
        pinned[[0, -1]] = True
        h = np.minimum(np.linspace(a, b, N), gaussian_filter1d(raw, 4, mode="nearest") - 34)
        h[0], h[-1] = a, b
        h = grade_limit(h, pinned, 0.08, ds)
    else:  # elevated
        base = gaussian_filter1d(raw, 10, mode="wrap" if r["id"] in ("ring", "scr_ring") else "nearest") + 60
        if r["id"] in ("ring", "ring_cross", "ring_cross_s", "scr_ring"):
            h = np.full(N, 75.0) if r["id"] == "ring" else np.full(N, 75.0)
        else:
            a = pv[0] if pinned[0] else 75.0; b = pv[-1] if pinned[-1] else ELEV_END.get(r["id"], raw[-1])
            h = np.linspace(a, b, N)
            gref = raw.copy()
            for q in done:
                if q["mode"] != "ground": continue
                if r["cls"] == "ramp" and min(np.hypot(*(q["P"] - P[0]).T).min(), np.hypot(*(q["P"] - P[-1]).T).min()) * SCALE < q["width"] / 2 + 20: continue  # v4.14: the road the ramp lands on
                for i, (x, y) in enumerate(P):
                    dd = np.hypot(q["P"][:, 0] - x, q["P"][:, 1] - y); k = int(dd.argmin())
                    if dd[k] < 60 / SCALE: gref[i] = max(gref[i], q["h"][k])
            need = gref + 35
            if r["id"] == "minato_link" or r["cls"] == "ramp":  # v4.15: over open ground it only needs to clear the terrain; 22 over roads
                groad = np.where(gref > raw + 0.5, gref, -1e9); need = np.maximum(groad + 22, raw + 8)
            need[:5] = -1e9; need[-5:] = -1e9
            fe = ELEV_FLAT_END.get(r["id"])
            if fe:
                arc = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]) * SCALE
                kf = int(np.searchsorted(arc, arc[-1] - fe)); h[kf:] = b; h[:kf + 1] = np.linspace(a, b, kf + 1); pinned[kf:] = True
            h = np.maximum(h, need)
            if r["cls"] == "ramp" or r["id"] == "minato_link":  # v4.14: no dip-then-climb on a deck: hold the height instead
                h = np.maximum.accumulate(h[::-1])[::-1] if a >= b else np.maximum.accumulate(h)
            pinned[[0, -1]] = True; h[0], h[-1] = a, b
            h = grade_limit(h, pinned, r["max_grade"], ds)
    g = np.abs(np.diff(h)) / ds
    r["h"] = h; r["achieved_grade"] = float(g.max()) if len(g) else 0.0
    r["clearance_min"] = float((h - raw).min())
    return r

# build ordered list, injecting switchbacks after skyline + pass
for r in ROADS: r["P"] = sample_path(r["d"])
order = []
WATER0 = (ocean | bay | lake1 | lake2 | river).astype(np.uint8)
WDIST = cv2.distanceTransform((1 - WATER0).astype(np.uint8), cv2.DIST_L2, 5)  # px to nearest water
OVERPASS = {"midtown_n2": [(600, 845)], "market_st": [(480, 1105, 58.0)], "sakura_coast": [(630, 1105, 48.0)]}  # v4.4 tunnel cut; v4.14 U3 (Market St over the highway), U7 (highway over Beach Rd)
DIP = {"sakura_coast": [(480, 1105, 16.0, 70.0)], "market_st": [(480, 1105, -5.0, 135.0)], "beach_rd": [(630, 1105, 22.0, 45.0)]}  # U3: highway -15, Market St +5  # v4.14: (x, y, depth, flat half-length studs): U3 cut, U7 underpass
ELEV_END = {"minato_link": 48.0}
ELEV_FLAT_END = {"ic2_n": 210.0, "ic2_s": 210.0}  # v4.15: last N studs held at the deck height they merge onto  # v4.14: free elevated end height (IC3 split)
WATER_SPLIT = {"shrine_rd", "lake_loop", "pier_1", "pier_2", "pier_3", "pier_4"}  # Kaiko ends + quay keep v4.2 behaviour
BRIDGE_NAMES = {"shrine_rd": "Ryusei Bridge", "lake_loop": "Lake Inlet Bridge"}
def split_water(r):
    """v4.3: a ground road that crosses water becomes ground pieces + bridge pieces (bridges profiled last)."""
    P = r["P"]; N = len(P)
    if r["mode"] != "ground" or N < 4 or (r["id"] not in WATER_SPLIT and r["id"] not in OVERPASS): return [r], []
    ii = np.clip((P[:, 1] * PX).astype(int), 0, RES - 1); jj = np.clip((P[:, 0] * PX).astype(int), 0, RES - 1)
    wet = (WDIST[ii, jj] < (r["width"] / 2 + 6) / 4.0) if r["id"] in WATER_SPLIT else np.zeros(N, bool)
    for op in OVERPASS.get(r["id"], []): wet |= np.hypot(P[:, 0] - op[0], P[:, 1] - op[1]) < (op[2] if len(op) > 2 else 30.0) / SCALE
    if not wet.any(): return [r], []
    w = wet.copy(); ext = 1 if r["id"] in OVERPASS else 3  # v4.6: overpass deck only as long as the cut
    for k in np.nonzero(wet)[0]: w[max(0, k - ext):k + ext + 1] = True
    runs, k = [], 0
    while k < N:
        if w[k]:
            e = k
            while e + 1 < N and w[e + 1]: e += 1
            runs.append((k, e)); k = e + 1
        else: k += 1
    cuts, prev = [], 0
    for a, b in runs:
        if a - prev >= 3: cuts.append(("ground", prev, a))
        else: a = prev
        cuts.append(("bridge", a, min(b + 1, N - 1))); prev = min(b + 1, N - 1)
    if N - 1 - prev >= 3: cuts.append(("ground", prev, N - 1))
    elif cuts: cuts[-1] = (cuts[-1][0], cuts[-1][1], N - 1)
    grounds, bridges, gi, bi = [], [], 0, 0
    for mode, a, b in cuts:
        q = dict(r); q["P"] = P[a:b + 1].copy(); q["d"] = None; q["mode"] = mode
        if mode == "ground":
            q["id"] = r["id"] if gi == 0 else f"{r['id']}_{gi + 1}"; gi += 1; grounds.append(q)
        else:
            bi += 1; q["id"] = f"{r['id']}_br{bi}"; q["name"] = BRIDGE_NAMES.get(r["id"], r["name"] + " Bridge"); bridges.append(q)
    return grounds, bridges
LATE_BRIDGES = []
for r in ROADS:
    g_, b_ = split_water(r)
    order += g_; LATE_BRIDGES += b_
    if b_: print("WATER SPLIT", r["id"], [q["id"] for q in g_ + b_])
    if r["id"] == "kumo_bridge":
        for sw in SWITCH:
            sid, name, cls, S, E, side = sw[:6]; amp = sw[6] if len(sw) > 6 else 38
            order.append(dict(id=sid, name=name, cls=cls, mode="ground", d=None, S=S, E=E, side=side, amp=amp,
                              width=36 if cls in ("exit", "hillclimb") else 64,
                              lanes=2 if cls in ("exit", "hillclimb") else 4,
                              max_grade={"skyline": .10, "exit": .12, "hillclimb": .14, "pass": .08}[cls]))

order += LATE_BRIDGES
# v4.8: connect dead ends. Every ground road end that doesn't touch another road is extended straight to the
# nearest road if that is within 300 studs and roughly ahead (<= 70 deg). Ends that can't connect are listed
# as dead ends: a turnaround pad, or a barrier where the road will continue into an OSM zone in M3.
OSM_RECTS = []  # v4.20: Kirigaoka is built too
NO_EXTEND = {"pier_1", "pier_2", "pier_3", "pier_4", "beach_rd", "market_st", "market_st_2", "r4_access", "r5_access", "r6_access", "r7_access"}
def _segd(pt, Q):
    if len(Q) < 2: return (np.hypot(*(Q[0] - pt)) if len(Q) else 1e9), (Q[0] if len(Q) else pt)
    a = Q[:-1]; b = Q[1:]; ab = b - a
    t = np.clip(((pt - a) * ab).sum(1) / np.maximum((ab * ab).sum(1), 1e-9), 0, 1)
    c = a + ab * t[:, None]; dd = np.hypot(*(c - pt).T); k = int(dd.argmin())
    return dd[k], c[k]
DEAD_ENDS = []; nconn = 0
def _poly(q): return q["P"] if "P" in q else np.array([q["S"], q["E"]], float)
for r in order:
    if r["mode"] != "ground" or "P" not in r: continue
    P = r["P"]
    if len(P) > 4 and np.hypot(*(P[0] - P[-1])) * SCALE < 20: continue  # closed loop
    for e in (0, -1):
        pt = P[e]; inward = P[1] if e == 0 else P[-2]
        touching = False; best = None
        for q in order:
            qp_ = _poly(q)
            if q is r: continue
            if q["mode"] in ("elevated", "tunnel") and not (r.get("cls") == "ramp" and q["mode"] == "elevated"):  # v4.9 (v4.14: a ramp may leave a deck's side): a deck or tunnel counts only at its own end (portal / ramp foot)
                if min(np.hypot(*(qp_[0] - pt)), np.hypot(*(qp_[-1] - pt))) * SCALE > q["width"] / 2 + 6: continue
            dd, c = _segd(pt, qp_)
            if dd * SCALE < q["width"] / 2 + 6:
                touching = True
                if dd * SCALE > 3:  # v4.9: snap the end onto the other road's centreline (no 6-stud gap, no overshoot)
                    # v4.10: also drop the points next to the end that still lie inside the other road (no fold-back)
                    inside = [_segd(P[i_], qp_)[0] * SCALE < q["width"] / 2 for i_ in range(len(P))]
                    if e == 0:
                        k_ = 1
                        while k_ < len(P) - 2 and inside[k_]: k_ += 1
                        r["P"] = np.vstack([c[None, :], P[k_:]])
                    else:
                        k_ = len(P) - 2
                        while k_ > 1 and inside[k_]: k_ -= 1
                        r["P"] = np.vstack([P[:k_ + 1], c[None, :]])
                    P = r["P"]; nconn += 1
                break
            if q["mode"] in ("ground", "bridge") and (best is None or dd < best[0]): best = (dd, c, q)
        if touching: continue
        out = pt - inward; out = out / max(np.hypot(*out), 1e-9)
        base_id = r["id"].split("_br")[0]
        x, y = pt
        if any(x0 - 60 <= x <= x1 + 60 and y0 - 60 <= y <= y1 + 60 for x0, y0, x1, y1 in OSM_RECTS) and \
                any(x0 - 4 <= x + out[0] * 20 <= x1 + 4 and y0 - 4 <= y + out[1] * 20 <= y1 + 4 for x0, y0, x1, y1 in OSM_RECTS):
            DEAD_ENDS.append(dict(road=r["id"], end=0 if e == 0 else 1, xy=(float(x), float(y)), out=(float(out[0]), float(out[1])),
                                  width=r["width"], kind="osm_stub"))  # v4.10: heading into an OSM zone: barrier, keep the road
            continue
        hit = None
        if base_id not in NO_EXTEND:  # straight ahead first: the first road centreline within 300 studs
            for t_ in np.arange(16, 301, 8) / SCALE:
                qp = pt + out * t_
                for q in order:
                    if q is r or q["mode"] not in ("ground", "bridge"): continue  # (ray)
                    dd, c = _segd(qp, _poly(q))
                    if dd * SCALE < 6: hit = qp; break
                if hit is not None: break
        if hit is not None:
            v = hit - pt; L = np.hypot(*v); n = max(1, int(np.ceil(L * SCALE / 16)))
            ext = np.array([pt + v * (i / n) for i in range(1, n + 1)])
            r["P"] = np.vstack([ext[::-1], P]) if e == 0 else np.vstack([P, ext]); P = r["P"]; nconn += 1
            continue
        if base_id not in NO_EXTEND and best is not None and best[0] * SCALE <= 300:
            v = best[1] - pt; L = np.hypot(*v)
            if np.degrees(np.arccos(np.clip((v / L) @ out, -1, 1))) <= 70:
                n = max(1, int(np.ceil(L * SCALE / 16)))
                ext = np.array([pt + v * (i / n) for i in range(1, n + 1)])
                r["P"] = np.vstack([ext[::-1], P]) if e == 0 else np.vstack([P, ext]); P = r["P"]; nconn += 1
                continue
        # stub past a crossing: trim back to the crossing if it is within 300 studs
        N_ = len(P); idx = range(0, N_) if e == 0 else range(N_ - 1, -1, -1); cut = None
        for cnt, i in enumerate(idx):
            if cnt * SAMPLE * SCALE > 300: break
            for q in order:
                if q is r or q["mode"] in ("elevated", "tunnel"): continue
                dd, c = _segd(P[i], _poly(q))
                if dd * SCALE < 9: cut = i; break
            if cut is not None: break
        if cut is not None and base_id not in NO_EXTEND and (len(P) - cut if e == 0 else cut + 1) >= 3:
            r["P"] = P[cut:] if e == 0 else P[:cut + 1]; P = r["P"]; nconn += 1
            continue
        x, y = pt; osm = any(x0 - 60 <= x <= x1 + 60 and y0 - 60 <= y <= y1 + 60 for x0, y0, x1, y1 in OSM_RECTS)
        DEAD_ENDS.append(dict(road=r["id"], end=0 if e == 0 else 1, xy=(float(x), float(y)), out=(float(out[0]), float(out[1])),
                              width=r["width"], kind="osm_stub" if osm else "turnaround"))
for r in order:  # tunnels whose portal end has no road yet (they lead into an OSM zone): barrier until M3
    if r["mode"] != "tunnel": continue
    for e in (0, -1):
        pt = r["P"][e]; inward = r["P"][1] if e == 0 else r["P"][-2]
        if any(_segd(pt, _poly(q))[0] * SCALE < q["width"] / 2 + 6 for q in order if q is not r): continue
        out = pt - inward; out = out / max(np.hypot(*out), 1e-9); x, y = pt
        osm = any(x0 - 60 <= x <= x1 + 60 and y0 - 60 <= y <= y1 + 60 for x0, y0, x1, y1 in OSM_RECTS)
        DEAD_ENDS.append(dict(road=r["id"], end=0 if e == 0 else 1, xy=(float(x), float(y)), out=(float(out[0]), float(out[1])),
                              width=r["width"], kind="osm_stub" if osm else "turnaround"))
print("DEAD END CONNECTIONS", nconn, "| remaining", len(DEAD_ENDS), [(d_["road"], d_["kind"]) for d_ in DEAD_ENDS])
for r in order:
    if "S" in r:
        # endpoint heights from existing roads (or terrain), choose legs to hit the grade
        a = near_existing(*r["S"], "ground", True); b = near_existing(*r["E"], "ground", True)
        a = terrain_at(*r["S"]) if a is None else a
        b = terrain_at(*r["E"]) if b is None else b
        if r["id"] == "hill_climb": b = hs(900.0)
        if r["id"] == "skyline_summit": a = hs(900.0)
        need = abs(a - b) / (r["max_grade"] * 0.9) / SCALE  # plan units
        one = r["id"] in ("hill_climb", "skyline_summit", "skyline_shrine", "k4")
        D = float(np.hypot(*np.subtract(r["E"], r["S"]))); hpmax = max(0, int((D - 320 / SCALE - 140 / SCALE) // (140 / SCALE)))
        legs, amp, P = 0, 0.0, resample(np.array([r["S"], r["E"]], float))
        if plen(P) < need:
            best = None
            for hp in range(1, hpmax + 1):
                for amp_try in np.arange(14.0, max(r["amp"], 14.0) * 1.7 + 0.1, 1.0):
                    Q = switchback(r["S"], r["E"], hp, amp_try, r["side"], one)
                    if plen(Q) >= need: best = (hp, amp_try, Q); break
                if best: break
            if best is None: best = (hpmax, r["amp"], switchback(r["S"], r["E"], hpmax, r["amp"], r["side"], one))
            legs, amp, P = best
        r["amp_used"] = round(amp, 1)
        r["P"] = P; r["legs"] = legs; r["d"] = None
        N = len(P); h = np.linspace(a, b, N)
        lp, lv = level_pins(P)
        if lp.any():
            a2 = lv[lp][0]; k0 = int(np.where(lp)[0].max()) + 1 if lp[0] else 0
            k1 = int(np.where(lp)[0].min()) if lp[-1] and not lp[0] else N
            h = np.full(N, a2)
            if lp[0]: h[k0:] = np.linspace(a2, b, N - k0)
            else: h[:k1] = np.linspace(a, a2, k1)
        raw = np.array([terrain_at(x, y) for x, y in P])
        r["h"] = h; r["achieved_grade"] = float((np.abs(np.diff(h)) / (SAMPLE * SCALE)).max())
        r["clearance_min"] = float((h - raw).min())
        done.append(dict(P=P, h=h, mode="ground", id=r["id"], width=r["width"]))
        continue
    profile(r)
    done.append(dict(P=r["P"], h=r["h"], mode=r["mode"], id=r["id"], width=r["width"]))

# v4.3: junction mouths flush. Every ground road is pinned to the earlier ground road it meets or crosses,
# across that road's whole width, then re-graded so the change blends in (fixes 3-6 stud lips at junctions).
gdone = []
for r in order:
    if r["mode"] != "ground":
        continue
    P, h = r["P"], r["h"].copy(); pin = np.zeros(len(P), bool); val = np.zeros(len(P))
    for q in gdone:
        lim = (q["width"] / 2 + 4) / SCALE
        near = np.zeros(len(P), bool); kk = np.zeros(len(P), int)
        for i, (x, y) in enumerate(P):
            dd = np.hypot(q["P"][:, 0] - x, q["P"][:, 1] - y); kk[i] = int(dd.argmin()); near[i] = dd[kk[i]] < lim
        # pin only real junction mouths: a run of near points no longer than the mouth itself (not a tangent merge)
        i = 0; maxrun = int(np.ceil(2 * lim * SCALE / 16.0)) + 2
        while i < len(P):
            if near[i]:
                e = i
                while e + 1 < len(P) and near[e + 1]: e += 1
                js = range(i, e + 1) if e - i + 1 <= maxrun else \
                     (range(i, min(e + 1, i + maxrun)) if i == 0 else (range(max(i, e + 1 - maxrun), e + 1) if e == len(P) - 1 else range(0)))
                if True:
                    for j in js:
                        if not pin[j]: pin[j] = True; val[j] = q["h"][kk[j]]
                i = e + 1
            else: i += 1
    if pin.any() and np.abs(h[pin] - val[pin]).max() > 0.5:
        h[pin] = val[pin]
        h = grade_limit(h, pin, r["max_grade"] * 1.15, SAMPLE * SCALE)
        r["h"] = h
    gdone.append(r)
# v4.4: level landings at every ground junction. Each node takes the height of the earliest road through it;
# every ground road point within the landing radius is pinned to it, then each road is re-graded around it.
RANKC = {"highway": 5, "pass": 4, "skyline": 4, "arterial": 3, "circuit": 3, "connector": 2, "local": 1, "exit": 1,
         "hillclimb": 1, "alley": 0, "ramp": 1}
gr = [r for r in order if r["mode"] == "ground"]
nodes = []  # (x, y, h, radius)
for r in gr:
    for e in (0, len(r["P"]) - 1):
        x, y = r["P"][e]; best = None
        for q in gr:
            if q is r: continue
            dd = np.hypot(q["P"][:, 0] - x, q["P"][:, 1] - y); k = int(dd.argmin())
            if dd[k] < (q["width"] / 2 + 6) / SCALE and (k <= 3 or k >= len(q["P"]) - 4):  # end meets end only
                key = (RANKC.get(q["cls"], 1), -order.index(q))
                if best is None or key > best[0]: best = (key, q, k)
        if best is None: continue
        q, k = best[1], best[2]
        if (RANKC.get(r["cls"], 1), -order.index(r)) > best[0]: hn = float(r["h"][e])  # r is the bigger road: others yield
        else: hn = float(q["h"][k])
        rad = (max(q["width"], r["width"]) / 2 + 10) / SCALE
        if any(np.hypot(n[0] - x, n[1] - y) < rad for n in nodes): continue
        nodes.append((x, y, hn, rad))
for r in gr:
    pin = np.zeros(len(r["P"]), bool); val = np.zeros(len(r["P"]))
    for x, y, hn, rad in nodes:
        m = np.hypot(r["P"][:, 0] - x, r["P"][:, 1] - y) < rad
        pin |= m; val[m] = hn
    if pin.any():
        h = r["h"].copy(); h[pin] = val[pin]
        r["h"] = grade_limit(h, pin, r["max_grade"] * 1.2, SAMPLE * SCALE)
print("LANDINGS", len(nodes))
# v4.7: level approach at T-junctions. A road ending on another road is pinned to that road's surface from
# its end out to (other half width + 0.75 x own width), so an acute or steep approach has no raised corner.
napp = 0
for r in gr:
    N = len(r["P"]); pin = np.zeros(N, bool); val = np.zeros(N)
    for e, step in ((0, 1), (N - 1, -1)):
        x, y = r["P"][e]; best = None
        for q in gr:
            if q is r: continue
            dd = np.hypot(q["P"][:, 0] - x, q["P"][:, 1] - y); k = int(dd.argmin())
            if dd[k] < (q["width"] / 2 + 6) / SCALE and 3 < k < len(q["P"]) - 4 and (best is None or dd[k] < best[0]):
                best = (dd[k], q)
        if best is None: continue
        q = best[1]; reach = (q["width"] / 2 + 0.75 * r["width"]) / SCALE; i = e
        cap = int(np.ceil(reach * SCALE / 16.0)) + 1  # never along a tangent merge
        while 0 <= i < N and abs(i - e) < cap:
            dd = np.hypot(q["P"][:, 0] - r["P"][i, 0], q["P"][:, 1] - r["P"][i, 1]); k = int(dd.argmin())
            if dd[k] >= reach: break
            pin[i] = True; val[i] = q["h"][k]; i += step
        napp += 1
    if pin.any():
        h = r["h"].copy(); h[pin] = val[pin]
        r["h"] = grade_limit(h, pin, r["max_grade"] * 1.2, SAMPLE * SCALE)
print("T-APPROACHES", napp)
# v4.13 (owner hand drive, D2 bumps): final vertical-curve pass on every ground road. Anything shared with
# another road (crossings, junction mouths, landings, T-approaches, level platforms, deck/bridge/tunnel joins)
# stays exactly where it is; everything else is rounded so grade changes <= 2% per 16 studs.
from scipy.spatial import cKDTree
_trees = {q["id"]: cKDTree(q["P"]) for q in order}
_eased = []
for r in gr:
    P = r["P"]; N = len(P)
    if N < 5: continue
    pin = np.zeros(N, bool); pin[[0, -1]] = True
    lp, _ = level_pins(P); pin |= lp
    for q in order:
        if q is r: continue
        bq, br_ = q["id"].split("_br")[0].rstrip("_2"), r["id"].split("_br")[0].rstrip("_2")
        if {bq, br_} in ({"beach_rd", "sakura_coast"}, {"market_st", "sakura_coast"}): continue  # v4.15: grade-separated, not shared
        rad = (q["width"] / 2 + r["width"] / 2 + 8) / SCALE if q["mode"] == "ground" else (r["width"] / 2 + 8) / SCALE
        d, _k = _trees[q["id"]].query(P)
        if q["mode"] == "ground": pin |= d < rad
        else:  # decks/tunnels: only where they join this road (their end samples)
            e = np.array([q["P"][0], q["P"][-1]]); de = np.min(np.hypot(P[:, None, 0] - e[None, :, 0], P[:, None, 1] - e[None, :, 1]), 1)
            pin |= de < rad
    for x, y, hn, rad in nodes: pin |= np.hypot(P[:, 0] - x, P[:, 1] - y) < rad
    h0 = r["h"].copy()
    if np.hypot(*(P[0] - P[-1])) * SCALE < 2:  # v4.18: closed loop: one height at the seam
        h0[0] = h0[-1] = 0.5 * (h0[0] + h0[-1])
    r["h"] = ease_vertical(h0, pin, r["max_grade"] * 1.15, SAMPLE * SCALE)
    _eased.append((r["id"], float(np.abs(r["h"] - h0).max())))
print("EASED", len(_eased), "max shift", max(_eased, key=lambda t: t[1]))
# v4.15: elevated ramps get vertical curves too; the deck they leave is prepended (fixed) so the join is rounded as well
_byid = {q["id"]: q for q in order}
for rid, parent in (("ic3_n", "minato_link"), ("ic3_s", "minato_link"), ("ic2_n", None), ("ic2_s", None), ("ic1_ramp", "spur")):
    r = _byid[rid]; h = r["h"].astype(float)
    if parent:
        pq = _byid[parent]; kq = int(np.hypot(*(pq["P"] - r["P"][0]).T).argmin())
        tail = pq["h"][max(0, kq - 5):kq + 1].astype(float); h[0] = tail[-1]
        if rid == "ic1_ramp":  # v4.16: while the ramp is still over the spur deck, it is the deck
            dsp = np.array([np.hypot(*(pq["P"] - pt).T).min() for pt in r["P"]]) * SCALE
            kk = [int(np.hypot(*(pq["P"] - pt).T).argmin()) for pt in r["P"]]
            on = dsp < pq["width"] / 2 + 2; h[on] = pq["h"][np.array(kk)[on]]
        hh = np.concatenate([tail[:-1], h]); pin = np.zeros(len(hh), bool); pin[:len(tail)] = True; pin[-(4 if rid == "ic1_ramp" else 1):] = True
        if rid == "ic1_ramp": pin[len(tail) - 1:][on] = True
        if rid in ("ic3_n", "ic3_s"):  # v4.16: level with East Hwy from its edge in
            hw = _byid["east_hwy_n"]; dh = np.array([np.hypot(*(hw["P"] - pt).T).min() for pt in r["P"]]) * SCALE
            kh = [int(np.hypot(*(hw["P"] - pt).T).argmin()) for pt in r["P"]]; edge = dh < hw["width"] / 2 + 2
            hh[len(tail) - 1:][edge] = hw["h"][np.array(kh)[edge]]; pin[len(tail) - 1:] |= edge
        r["h"] = ease_vertical(hh, pin, r["max_grade"] * 1.1, SAMPLE * SCALE)[len(tail) - 1:]
    else:
        pin = np.zeros(len(h), bool); pin[[0, -1]] = True
        arc = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(r["P"], axis=0).T))]) * SCALE
        pin |= arc > arc[-1] - 60  # last 60 studs stay on the ring
        r["h"] = ease_vertical(h, pin, r["max_grade"] * 1.1, SAMPLE * SCALE)
# v4.14: re-tie every bridge piece to its ground neighbours' final end heights (passes above may have moved them)
for r in order:
    if r["mode"] != "bridge" or "_br" not in r["id"]: continue
    base = r["id"].split("_br")[0]; ends = []
    for pt in (r["P"][0], r["P"][-1]):
        hv = None
        for q in gr:
            if q["id"] == base or q["id"].startswith(base + "_"):
                for e in (0, -1):
                    if np.hypot(*(q["P"][e] - pt)) * SCALE < 2: hv = float(q["h"][e])
        ends.append(hv)
    if ends[0] is None and ends[1] is None: continue
    a = ends[0] if ends[0] is not None else ends[1]; b = ends[1] if ends[1] is not None else ends[0]
    t = np.linspace(0, 1, len(r["P"])); r["h"] = a + (b - a) * t + {"shrine_rd_br1": 8}.get(r["id"], 0) * np.sin(np.pi * t)
# v4.20: Kirigaoka heights come from the reshaped hillside itself (smoothed), so every junction agrees by construction.
# Where a street meets an older road, the difference is taken up at KG_K grade.
KG_K = 0.07  # extra grade used to take up the difference
_kgT = cv2.GaussianBlur(TERRAIN_RAW.astype(np.float32), (0, 0), 6)
def _kgh(P):
    mx = (P[:, 0] * PX - 0.5).astype(np.float32).reshape(1, -1); my = (P[:, 1] * PX - 0.5).astype(np.float32).reshape(1, -1)
    return cv2.remap(_kgT, mx, my, cv2.INTER_LINEAR)[0].astype(float)
_kg = [r for r in order if r["id"].startswith("kg_")]
_old = [q for q in order if q["mode"] == "ground" and not q["id"].startswith("kg_")]
for q in _old:  # an older road that ENDS in a Kirigaoka street moves its end to the hillside, eased over up to 700 studs
    for e in (0, -1):
        p = q["P"][e]
        near = [r for r in _kg if np.hypot(*(r["P"] - p).T).min() * SCALE < r["width"] / 2 + q["width"] / 2 + 8]
        if not near: continue
        d_ = float(_kgh(q["P"][[e]])[0] - q["h"][e])
        arc = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(q["P"], axis=0).T))]) * SCALE
        if e == -1: arc = arc[-1] - arc
        L_ = min(700.0, 0.85 * arc.max())
        if abs(d_) < 0.5 or L_ < 32: continue
        t_ = np.clip(1 - arc / L_, 0, 1)
        old_h = q["h"].copy(); q["h"] = q["h"] + d_ * t_
        for o_ in _old:  # roads that end on the moved stretch follow it
            if o_ is q: continue
            for e2 in (0, -1):
                dd = np.hypot(*(q["P"] - o_["P"][e2]).T); k = int(dd.argmin()); d2 = float(q["h"][k] - old_h[k])
                if dd[k] * SCALE > q["width"] / 2 + 8 or abs(d2) < 0.5 or abs(o_["h"][e2] - old_h[k]) > 2: continue
                a2 = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(o_["P"], axis=0).T))]) * SCALE
                if e2 == -1: a2 = a2[-1] - a2
                o_["h"] = o_["h"] + d2 * np.clip(1 - a2 / min(500.0, 0.85 * a2.max()), 0, 1)
                print("KG FOLLOW", o_["id"], "on", q["id"], round(d2, 1))
        g_ = np.abs(np.diff(q["h"])) / np.maximum(np.hypot(*np.diff(q["P"], axis=0).T) * SCALE, 1.0)
        print("KG END", q["id"], e, round(d_, 1), "over", round(L_), "max grade", round(float(g_.max()), 3))
_anch = []  # (point, height difference) where Kirigaoka streets meet older roads
for r in _kg:
    base = _kgh(r["P"])
    for i, p in enumerate(r["P"]):
        for q in _old:
            dd = np.hypot(*(q["P"] - p).T); k = int(dd.argmin())
            if dd[k] * SCALE < q["width"] / 2 + 8: _anch.append((p, float(q["h"][k]) - base[i]))
_AP = np.array([a_[0] for a_ in _anch]); _AD = np.array([a_[1] for a_ in _anch])
for r in _kg:
    h = _kgh(r["P"])
    for i, p in enumerate(r["P"]):
        dd = np.hypot(*(_AP - p).T) * SCALE
        k = int(dd.argmin())
        if dd[k] < 6: h[i] += float(_AD[k]); continue
        h[i] += max(0.0, float((_AD - KG_K * dd).max())) + min(0.0, float((_AD + KG_K * dd).min()))
    r["h"] = h
    g_ = np.abs(np.diff(h)) / np.maximum(np.hypot(*np.diff(r["P"], axis=0).T) * SCALE, 1.0)
    r["achieved_grade"] = float(g_.max()) if len(g_) else 0.0
print("KG ANCHORS", len(_anch), "max diff", round(float(np.abs(_AD).max()), 1))
# v4.21: (1) pieces the builder found to lie inside other streets, or to fold back on themselves, are dropped from the data.
KG_DROP = {f"kg_{i:03d}" for i in [1, 38] + list(range(104, 108)) + list(range(109, 116)) + list(range(117, 139))}
KG_CUT = {"kg_006": (0, -4), "kg_032": (0, 6), "kg_061": (0, 13), "kg_069": (0, 4), "kg_079": (4, None), "kg_092": (0, 19)}
order = [r for r in order if r["id"] not in KG_DROP]
for r in order:
    if r["id"] in KG_CUT:
        a_, b_ = KG_CUT[r["id"]]; r["P"] = r["P"][a_:b_]; r["h"] = r["h"][a_:b_]
# v4.22 (owner, 22 Dec: "all the roads in the hillside are uneven, have broken parts or are lumpy"): the whole district lies in ONE plane.
# Streets are flat slabs in that plane (BuildKirigaoka.luau), the ground is flat tiles, and each older road joins over a smooth ribbon.
from shapely.geometry import LineString, Point, Polygon, box as sbox
from shapely.ops import unary_union
import shapely, shapely.ops
order = [r for r in order if r["id"] not in ("kg_002", "kg_003")]
_S = lambda P: np.asarray(P, float) * SCALE - HALF   # plan -> studs
_U = lambda P: (np.asarray(P, float) + HALF) / SCALE
_byid = {r["id"]: r for r in order}
KG_IN = ["kirigaoka_e", "bamboo_lane", "kn_1", "th_1", "kirigaoka_w", "hanamori_rd", "h2_2", "kirigaoka_gate"]
_loop0 = Polygon(_S(_byid["kg_000"]["P"])).buffer(0)
_hk = LineString(_S(_byid["hakuren_rd"]["P"]))
_lp = _loop0.difference(_hk.buffer(125))   # the loop used to overlap Hakuren Road at the north-east corner
if _lp.geom_type != "Polygon": _lp = max(_lp.geoms, key=lambda g: g.area)
KG_POLY = _lp.buffer(-60).buffer(60)
_ring = np.array(KG_POLY.exterior.simplify(0.5).coords)
_r0 = _byid["kg_000"]; _r0["P"] = resample(_U(_ring)); _r0["d"] = "Z"
# plane: least squares through the heights the older roads arrive at
_an = []
for k_ in KG_IN:
    q = _byid[k_]; Q = _S(q["P"]); e = min((0, -1), key=lambda e_: Point(Q[e_]).distance(KG_POLY.exterior)) if k_ != "kirigaoka_w" else None
    if e is None: k = int(np.abs(Q[:, 0] - 1381).argmin())
    else: k = 0 if e == 0 else len(Q) - 1
    _an.append((k_, Q[k, 0], Q[k, 1], float(q["h"][k]), {"h2_2": .6, "kirigaoka_e": 2.0}.get(k_, 1.0)))
_A = np.array([[a[1] - 2533, a[2] + 1623, 1] for a in _an]); _w = np.sqrt([a[4] for a in _an])
KG_C = np.linalg.lstsq(_A * _w[:, None], np.array([a[3] for a in _an]) * _w, rcond=None)[0]
def kg_plane(X, Z): return KG_C[0] * (np.asarray(X) - 2533) + KG_C[1] * (np.asarray(Z) + 1623) + KG_C[2]
print("KG PLANE", KG_C.round(4), "grade", round(float(np.hypot(*KG_C[:2])), 4))
# streets: inside the loop only, in the plane
_new = []
for r in order:
    if not r["id"].startswith("kg_") or r["id"] in ("kg_000", "kg_028"): _new.append(r); continue
    c = LineString(_S(r["P"])).intersection(KG_POLY.buffer(1))
    if c.is_empty: continue
    if c.geom_type != "LineString": c = max(c.geoms, key=lambda g: g.length)
    if c.length < 12: continue
    r["_c"] = c; _new.append(r)
order = _new
_lanes = [r for r in order if "_c" in r]; _lring = KG_POLY.exterior.buffer(14)
for r in list(_lanes):
    c = r["_c"]; oth = unary_union([o["_c"].buffer(o["width"] / 2) for o in _lanes if o is not r] + [_lring])
    free = [not oth.intersects(Point(c.coords[e])) for e in (0, -1)]
    if any(free) and c.length < 70: order.remove(r); _lanes.remove(r); print("KG STUB dropped", r["id"], round(c.length)); continue
    for e in (0, -1):  # a wide street that ends on the loop at a shallow angle stops before its corners show on the far side
        for _ in range(20):
            Q = np.array(c.coords); a_, b_ = (Q[0], Q[1]) if e == 0 else (Q[-1], Q[-2]); t_ = (b_ - a_) / np.hypot(*(b_ - a_)); n_ = np.array([-t_[1], t_[0]]) * r["width"] / 2
            if all(KG_POLY.buffer(13).contains(Point(a_ + n_ * f_)) for f_ in (1, -1)) or c.length < 60: break
            c = shapely.ops.substring(c, 4, c.length) if e == 0 else shapely.ops.substring(c, 0, c.length - 4)
    r["P"] = resample(_U(np.array(c.coords)))

KG_RIB = []; VERGE = 40.0; KG_LINK_X = float(os.environ.get("KGX", 3830))
def _ease(q, e, target, L_):
    arc = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(q["P"], axis=0).T))]) * SCALE
    if e == -1: arc = arc[-1] - arc
    L_ = min(L_, 0.85 * arc.max()); d_ = float(target - q["h"][e]); old_h = q["h"].copy()
    t_ = np.clip(1 - arc / L_, 0, 1); t_ = t_ * t_ * (3 - 2 * t_) if abs(d_) < 6 else t_
    q["h"] = q["h"] + d_ * t_
    for o_ in order:  # roads that end on the moved stretch follow it
        if o_ is q or o_["mode"] != "ground" or o_["id"].startswith("kg_"): continue
        for e2 in (0, -1):
            dd = np.hypot(*(q["P"] - o_["P"][e2]).T); k = int(dd.argmin()); d2 = float(q["h"][k] - old_h[k])
            if dd[k] * SCALE > q["width"] / 2 + 8 or abs(d2) < 0.3 or abs(o_["h"][e2] - old_h[k]) > 2: continue
            a2 = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(o_["P"], axis=0).T))]) * SCALE
            if e2 == -1: a2 = a2[-1] - a2
            o_["h"] = o_["h"] + d2 * np.clip(1 - a2 / min(500.0, 0.85 * a2.max()), 0, 1)
            print("KG FOLLOW", o_["id"], "on", q["id"], round(d2, 1))
def ribbon(name, w, path, hB, tail=0.0):
    """path: from the loop's centreline outward (studs). Surface = plane*(1-u) + hB*u, u smooth from the loop's edge to the far end."""
    ln = LineString(path); D_ = np.arange(0, ln.length + 2, 4.0); pp = np.array([ln.interpolate(min(d, ln.length)).coords[0] for d in D_])
    sm = gaussian_filter1d(np.vstack([2 * pp[0] - pp[:0:-1], pp, 2 * pp[-1] - pp[-2::-1]]), 9, axis=0)[len(pp) - 1:2 * len(pp) - 1]; sm[0], sm[-1] = pp[0], pp[-1]
    ln = LineString(sm); s0 = 14 + 4.0; L = ln.length; n = int(np.ceil(L / 8)); secs = []; C = []
    for k in range(n + 1):
        s_ = L * k / n; p = np.array(ln.interpolate(s_).coords[0]); a = np.array(ln.interpolate(max(s_ - 4, 0)).coords[0]); b = np.array(ln.interpolate(min(s_ + 4, L)).coords[0])
        t = (b - a) / np.hypot(*(b - a)); nr = np.array([-t[1], t[0]])
        row = []
        for o in (-w / 2, 0, w / 2):
            q = p + nr * o; d_o = max(Point(q).distance(KG_POLY) - 17.0, 0.0); u = 1.0 if s_ >= L - tail - 0.1 else d_o / (d_o + max(L - tail - s_, 0.0) + 1e-6); u = u * u * (3 - 2 * u); row.append((q[0], float(kg_plane(*q)) * (1 - u) + hB(*q) * u, q[1]))
        secs.append(row); C.append(row[1])
    KG_RIB.append(dict(id=name, width=w, secs=secs))
    return np.array(C)
_TRIM = {"kirigaoka_w": 82.0, "kirigaoka_gate": 125.0}
for k_ in KG_IN:
    q = _byid[k_]; Q = _S(q["P"])
    if k_ == "kirigaoka_w":  # comes from the Kurogane tunnel and runs on inside the district
        ins = LineString(Q).intersection(KG_POLY); ins = ins if ins.geom_type == "LineString" else max(ins.geoms, key=lambda g: g.length)
        order.append(dict(q, id="kg_139", name="Tunnel Street", cls="local", width=48, d=None, P=resample(_U(np.array(ins.coords))), h=None, max_grade=.1))
        k = int(np.argmin(np.hypot(*(Q - np.array(ins.coords)[0]).T))); q["P"] = np.vstack([q["P"][:k], _U([ins.coords[0]])]); q["h"] = q["h"][:k + 1]; e = -1
    else:
        e = min((0, -1), key=lambda e_: Point(Q[e_]).distance(KG_POLY.exterior))
        c = np.array(KG_POLY.exterior.interpolate(KG_POLY.exterior.project(Point(Q[e]))).coords[0])
        if np.hypot(*(Q[e] - c)) > 3:
            q["P"] = np.vstack([_U([c]), q["P"]]) if e == 0 else np.vstack([q["P"], _U([c])]); q["h"] = np.r_[q["h"][0], q["h"]] if e == 0 else np.r_[q["h"], q["h"][-1]]
    end = _S(q["P"][[e]])[0]
    if k_ != "kirigaoka_w": _ease(q, e, float(kg_plane(*end)), {"kirigaoka_gate": 330.0}.get(k_, 700.0))
    P = _S(q["P"]); h = np.asarray(q["h"], float)
    if e == -1: P = P[::-1]; h = h[::-1]
    arc = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; T = _TRIM.get(k_, 190.0); k = int(np.searchsorted(arc, T)); k = min(max(k, 2), len(P) - 3)
    d_ = P[k + 1] - P[k]; ds_ = np.hypot(*d_); d_ = d_ / ds_; g_ = float((h[k + 1] - h[k]) / ds_); p0, h0 = P[k].copy(), float(h[k])
    rk = {"highway": 4, "pass": 3, "arterial": 2, "connector": 1}.get(q["cls"], 0) * 0.02
    C = ribbon("kgc_" + k_, q["width"], P[:k + 1], lambda x, z, p0=p0, h0=h0, d_=d_, g_=g_, rk=rk: h0 + rk + g_ * ((x - p0[0]) * d_[0] + (z - p0[1]) * d_[1]))
    order.append(dict(q, id="kgc_" + k_, name=q["name"], d=None, P=_U(C[:, [0, 2]]), h=C[:, 1]))
    P, h = P[k:], h[k:]
    if e == -1: P = P[::-1]; h = h[::-1]
    q["P"] = _U(P); q["h"] = h.copy()
    gg = np.abs(np.diff(h)) / np.maximum(np.hypot(*np.diff(P, axis=0).T), 1); q["achieved_grade"] = float(gg.max())
    print("KG JOIN", k_, "plane", round(float(kg_plane(*end)), 1), "ribbon", round(float(arc[k])), "rest max grade", round(float(gg.max()), 3))
# Hakuren Road link: from the loop's north-east corner up to the pass further east, where the pass has come down to the hill's height
_l = _byid["kg_028"]; c = LineString(_S(_l["P"])).intersection(KG_POLY.buffer(1)); _l["P"] = resample(_U(np.array((c if c.geom_type == "LineString" else max(c.geoms, key=lambda g: g.length)).coords)))
H_ = _S(_byid["hakuren_rd"]["P"]); hh = np.asarray(_byid["hakuren_rd"]["h"], float)
k = int(np.abs(H_[:, 0] - KG_LINK_X).argmin()); d_ = H_[k + 1] - H_[k - 1]; ds_ = np.hypot(*d_); d_ = d_ / ds_; g_ = float((hh[k + 1] - hh[k - 1]) / ds_); p0, h0 = H_[k], float(hh[k]) + 0.03
st = np.array(KG_POLY.exterior.interpolate(KG_POLY.exterior.project(Point(3545, -2430))).coords[0])
t_ = np.linspace(0, 1, 40)[:, None]; n_ = np.array([-d_[1], d_[0]]); n_ = n_ if n_[1] > 0 else -n_; m1, m2 = st + np.array([110., -20.]), p0 - d_ * 25 + n_ * 105
bz = (1 - t_) ** 3 * st + 3 * (1 - t_) ** 2 * t_ * m1 + 3 * (1 - t_) * t_ ** 2 * m2 + t_ ** 3 * p0
C = ribbon("kgc_hakuren_link", 36, [tuple(p) for p in bz], lambda x, z: h0 + g_ * ((x - p0[0]) * d_[0] + (z - p0[1]) * d_[1]), tail=62.0)
order.append(dict(_l, id="kgc_hakuren_link", name="Hakuren Link", cls="local", width=36, d=None, P=_U(C[:, [0, 2]]), h=C[:, 1]))
print("KG LINK", st.round(), "->", p0.round(), "plane", round(float(kg_plane(*st)), 1), "pass", round(h0, 1))
for r in order:
    if r["id"].startswith("kg_"):
        X_ = _S(r["P"]); r["h"] = kg_plane(X_[:, 0], X_[:, 1])
    if r["id"].startswith("kg"):
        gg = np.abs(np.diff(r["h"])) / np.maximum(np.hypot(*np.diff(r["P"], axis=0).T) * SCALE, 1); r["achieved_grade"] = float(gg.max()); r.setdefault("clearance_min", 0.0)
for rb in KG_RIB:
    S_ = np.array(rb["secs"]); g3 = [np.abs(np.diff(S_[:, i, 1])) / np.maximum(np.hypot(np.diff(S_[:, i, 0]), np.diff(S_[:, i, 2])), .5) for i in range(3)]
    print("KG RIBBON", rb["id"], "sections", len(S_), "max grade left/centre/right", [round(float(g.max()), 3) for g in g3])
gr = [r for r in order if r["mode"] == "ground"]
# ---------------------------------------------------------------- flatten terrain under ground roads
R = np.zeros((RES, RES), np.float32); M = np.zeros((RES, RES), np.uint8)
for r in order:
    if r["mode"] != "ground" or r["id"].startswith("kg"): continue
    th = max(2, int(round((r["width"] + 16) / 4)))
    P = np.round(r["P"] * PX).astype(np.int32)
    for k in range(len(P) - 1):
        hv = float((r["h"][k] + r["h"][k + 1]) / 2)
        cv2.line(R, tuple(P[k]), tuple(P[k + 1]), hv, th)
        cv2.line(M, tuple(P[k]), tuple(P[k + 1]), 1, th)
water = (ocean | bay | lake1 | lake2 | river).astype(bool)
M[water] = 0
dist, lab = cv2.distanceTransformWithLabels((1 - M).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
ys, xs = np.nonzero(M == 1)
lut = np.zeros(lab.max() + 1, np.float32)
# label of each zero-pixel (road pixel)
lab_road = lab[ys, xs]
lut[lab_road] = R[ys, xs]
Rnear = lut[lab]
BLEND = 30.0  # px = 120 studs
s = np.clip(dist / BLEND, 0, 1); s = s * s * (3 - 2 * s)
TER = (Rnear * (1 - s) + TERRAIN_RAW * s).astype(np.float32)
TER[water] = TERRAIN_RAW[water]
TER[M == 1] = R[M == 1] - 0.5  # terrain just under the road parts
# v4.22: Kirigaoka's plane, the ribbons, and a blend back to the hillside outside
_jj, _ii = np.meshgrid(np.arange(RES), np.arange(RES)); _gx = _jj * 4.0 - 4748; _gz = _ii * 4.0 - 4748
def _mask(g):
    m = np.zeros((RES, RES), np.uint8)
    for p_ in (g.geoms if hasattr(g, "geoms") else [g]): cv2.fillPoly(m, [np.round((np.array(p_.exterior.coords) + 4748) / 4).astype(np.int32)], 1)
    return m == 1
_PL = kg_plane(_gx, _gz).astype(np.float32); KG_MASK = _mask(KG_POLY.buffer(16)); _ribz = unary_union([Polygon(np.vstack([np.array(rb["secs"])[:, 0][:, [0, 2]], np.array(rb["secs"])[::-1, 2][:, [0, 2]]])).buffer(0) for rb in KG_RIB])
_tm = _mask(KG_POLY.buffer(VERGE + 10)) & ~(_mask(_ribz.buffer(8)) & ~KG_MASK); _tv = np.where(_tm, np.where(KG_MASK, _PL - 0.3, _PL - 0.6), 0).astype(np.float32)
for rb in KG_RIB:
    S_ = np.array(rb["secs"]); g_ = Polygon(np.vstack([S_[:, 0][:, [0, 2]], S_[::-1, 2][:, [0, 2]]])).buffer(0).buffer(8); m_ = _mask(g_) & ~KG_MASK
    ys_, xs_ = np.nonzero(m_); c_ = S_[:, 1]
    for y_, x_ in zip(ys_, xs_):
        p_ = np.array([_gx[y_, x_], _gz[y_, x_]]); a_ = c_[:-1][:, [0, 2]]; b_ = c_[1:][:, [0, 2]]; ab = b_ - a_
        t_ = np.clip(((p_ - a_) * ab).sum(1) / (ab * ab).sum(1), 0, 1); q_ = a_ + ab * t_[:, None]; k = int(np.hypot(*(q_ - p_).T).argmin()); t = t_[k]
        l_, r_ = S_[k, 0] * (1 - t) + S_[k + 1, 0] * t, S_[k, 2] * (1 - t) + S_[k + 1, 2] * t
        w_ = r_[[0, 2]] - l_[[0, 2]]; o_ = float(np.clip((p_ - l_[[0, 2]]) @ w_ / (w_ @ w_), -.15, 1.15)); _tv[y_, x_] = l_[1] * (1 - o_) + r_[1] * o_ - 1.0; _tm[y_, x_] = True
_rb5 = _mask(Point(*to_studs(1000, 250)).buffer(116)); _tv[_rb5] = 261.4 - 3.3; _tm |= _rb5  # v4.23: the roundabout's ground, level under its slabs
_d2, _l2 = cv2.distanceTransformWithLabels((~_tm).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
_lu = np.zeros(_l2.max() + 1, np.float32); _lu[_l2[_tm]] = _tv[_tm]; _s2 = np.clip(_d2 / np.where((_gz < -2540) & (_gx < 3450), 62.0, 34.0), 0, 1); _s2 = _s2 * _s2 * (3 - 2 * _s2)
_keep = (M == 1) & ~_tm
_tq = next(r for r in order if r["id"] == "kurogane"); _keep |= _mask(LineString(_S(_tq["P"])).buffer(60)) & ~_tm   # tunnel cover as built
TER = np.where(_tm, _tv, np.where(_keep, TER, _lu[_l2] * (1 - _s2) + TER * _s2)).astype(np.float32); M[_tm] = 1

# re-measure clearance for elevated/bridges/tunnels against final terrain
for r in order:
    raw = np.array([terrain_at(x, y, TER) for x, y in r["P"]])
    r["clearance_min_final"] = float((r["h"] - raw).min())

# crossing clearance (deck above road below) and tunnel cover
issues = []
for a in order:
    if a["mode"] not in ("elevated", "bridge"): continue
    for b in order:
        if b is a or b["mode"] != "ground": continue
        if b.get("cls") == "ramp" and min(_segd(b["P"][0], a["P"])[0], _segd(b["P"][-1], a["P"])[0]) * SCALE < a["width"] / 2 + 6: continue  # v4.14: ramp joins this deck
        for i in range(0, len(a["P"]), 2):
            dd = np.hypot(b["P"][:, 0] - a["P"][i, 0], b["P"][:, 1] - a["P"][i, 1]); k = int(dd.argmin())
            if dd[k] < 25 / SCALE and 5 < i < len(a["P"]) - 6:
                c = a["h"][i] - b["h"][k]
                if c < 28: issues.append(("low_clearance", a["id"], b["id"], round(float(c), 1), [round(float(v)) for v in a["P"][i]]))
for a in order:
    if a["mode"] != "tunnel": continue
    cov = np.array([terrain_at(x, y, TER) for x, y in a["P"]]) - (a["h"] + 26)
    inner = cov[12:-12]
    a["cover_min"] = float(inner.min()) if len(inner) else 0
    if len(inner) and inner.min() < 0: issues.append(("thin_tunnel_cover", a["id"], round(float(inner.min()), 1)))
sw_ids = [r for r in order if "S" in r]
for i, a in enumerate(sw_ids):
    for b in order:
        if b is a or b["mode"] != "ground": continue
        for k in range(8, len(a["P"]) - 8, 2):
            dd = np.hypot(b["P"][:, 0] - a["P"][k, 0], b["P"][:, 1] - a["P"][k, 1]); j = int(dd.argmin())
            if dd[j] * SCALE < (a["width"] + b["width"]) / 2 + 10 and abs(a["h"][k] - b["h"][j]) > 3:
                issues.append(("switchback_overlap", a["id"], b["id"], [round(float(v)) for v in a["P"][k]])); break
for r in order:
    if r["mode"] != "ground": continue
    for q in r["P"][::3]:
        if water[min(int(q[1] * PX), RES - 1), min(int(q[0] * PX), RES - 1)]:
            issues.append(("road_in_water", r["id"], [round(float(v)) for v in q])); break
json.dump(issues, open(f"{OUT}/_issues.json", "w"))
print("ISSUES", len(issues)); [print(x) for x in issues[:40]]

# ---------------------------------------------------------------- dealership plots + car spawn points
LOTS = [(200,430),(385,365),(565,350),(625,485),(805,295),(940,325),(1045,385),(905,500),(750,640),(985,645),
        (985,745),(750,775),(885,885),(705,885),(425,730),(525,665),(460,885),(550,765),(155,695),(260,805),
        (115,885),(65,990),(230,1030),(515,1015),(625,1090),(845,1085),(945,1090),(1115,1085),(1135,425),(385,505),
        (155,525),(1015,285),(605,960),(865,1005),(1070,565),(65,665)]

PLOT_W, PLOT_D = 110, 120   # studs, plot-local -Z faces the road (tools/BuildCity.luau)
city_roads = [r for r in order if r["mode"] == "ground" and r["cls"] in ("arterial", "connector", "local", "circuit")]
blockers = [r for r in order if r["mode"] in ("ground", "elevated", "bridge")]
def plot_rect(c, look):  # corners in plan units
    f = np.array(look); rgt = np.array([-f[1], f[0]])
    hw, hd = (PLOT_W / 2 + 4) / SCALE, (PLOT_D / 2 + 4) / SCALE
    return np.array([c + rgt * a * hw + f * b * hd for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
def rect_hits(c, look, placed):
    poly = plot_rect(c, look).astype(np.float32)
    for r in blockers:
        if r["mode"] == "elevated" or r["cls"] in ("highway",): pad = 0
        for q in r["P"][::2]:
            if cv2.pointPolygonTest(poly, (float(q[0]), float(q[1])), True) > -r["width"] / 2 / SCALE: return True
    for p in placed:
        if np.hypot(*(p["c"] - c)) < 17: return True
    ci, cj = int(c[1] * PX), int(c[0] * PX)
    if water[min(ci, RES - 1), min(cj, RES - 1)]: return True
    return False
plots = []; pending_plots = []
def _plan_poly(P): return np.array(P, np.float32)
KG_GREEN = [_plan_poly(p) for p in _kgd["parks"] + _kgd["temples"]]
def in_green(c, look):
    pr = plot_rect(c, look)
    pts_ = [c] + list(pr) + [(pr[i] + pr[(i + 1) % 4]) / 2 for i in range(4)]
    return not (782 <= c[0] <= 1058 and 287 <= c[1] <= 503) or any(cv2.pointPolygonTest(g, (float(p[0]), float(p[1])), False) >= 0 for g in KG_GREEN for p in pts_)
kg_roads = [r for r in order if r["id"].startswith("kg_")]
OSM_ZONES = []  # v4.17: Shinbaya is built, its plots are placed now
for i, (lx, ly) in enumerate(LOTS):
    oz = [z for z in OSM_ZONES if z[0] <= lx < z[2] and z[1] <= ly < z[3]]
    if oz:
        X, Z = to_studs(lx, ly); pending_plots.append(dict(district=oz[0][4], approx_pos=[r3(X), r3(Z)])); continue
    cands = []
    is_kg = 770 <= lx < 1070 and 262 <= ly < 515
    for r in (kg_roads if is_kg else [q for q in city_roads if not q["id"].startswith("kg_")]):
        if len(r["P"]) < 5: continue
        dd = np.hypot(r["P"][:, 0] - lx, r["P"][:, 1] - ly); k = int(dd.argmin()); cands.append((dd[k], r, k))
    cands.sort(key=lambda t: t[0])
    ok = None
    for _, r, k0 in cands[:(25 if is_kg else 4)]:
        for dk in (0, 6, -6, 12, -12, 20, -20, 30, -30):
            k = int(np.clip(k0 + dk, 2, len(r["P"]) - 3))
            if any(np.hypot(*(r["P"][k] - np.array(dp[:2]))) * SCALE < dp[3] + 320 for key_, dps in DIP.items()
                   if r["id"] == key_ or r["id"].startswith(key_ + "_") for dp in dps): continue  # v4.14: no plot beside a dip or hump
            t = r["P"][k + 2] - r["P"][k - 2]; t = t / np.hypot(*t); n = np.array([-t[1], t[0]])
            for side in ((1, -1) if np.dot(np.array([lx, ly]) - r["P"][k], n) >= 0 else (-1, 1)):
                nn = n * side
                c = r["P"][k] + nn * (r["width"] / 2 + 8 + PLOT_D / 2) / SCALE
                look = -nn
                if not rect_hits(c, look, plots) and not (is_kg and in_green(c, look)):
                    ok = dict(c=c, look=look, h=float(r["h"][k]) + 0.05, road=r["id"]); break
            if ok: break
        if ok: break
    if ok is None:
        print("PLOT FAIL", i, lx, ly); continue
    if 670 <= lx < 1030 and 560 <= ly < 920:  # v4.17: Shinbaya Core plots (were pending) get new ids after D25; existing ids never change
        _nsb = sum(1 for q in plots if q.get("sb")); ok["id"] = f"D{26 + _nsb:02d}"; ok["sb"] = True
    elif is_kg:
        _nkg = sum(1 for q in plots if q.get("kg")); ok["id"] = f"D{32 + _nkg:02d}"; ok["kg"] = True
    else:
        ok["id"] = f"D{sum(1 for q in plots if not q.get('sb') and not q.get('kg')) + 1:02d}"
    plots.append(ok)
# v4.22: Kirigaoka's five plots stay exactly where v4.21 had them; height = the plane at the road's centre in front
_KGP = {'D32': (1936.9, -2450.9, -0.0, -1.0, 'kg_000'), 'D33': (2409.9, -2286.8, -0.0752, 0.9972, 'kg_034'), 'D34': (3225.4, -1531.6, 0.9664, -0.257, 'kg_036'), 'D35': (2729.4, -794.9, -0.0, 1.0, 'kg_000'), 'D36': (3134.4, -2079.7, 0.7671, -0.6416, 'kg_027')}
for p in plots:
    if p.get("kg"):
        x_, z_, lx_, lz_, rd_ = _KGP[p["id"]]; p["c"] = _U([x_, z_]); p["look"] = np.array([lx_, lz_]); p["road"] = rd_
        w_ = next(r["width"] for r in order if r["id"] == rd_); f_ = PLOT_D / 2 + 8; p["h"] = float(kg_plane(x_ + lx_ * f_ - lz_ * 30, z_ + lz_ * f_ + lx_ * 30)) + 0.05
# flatten terrain under plots (keep roads untouched)
PM = np.zeros((RES, RES), np.uint8); PH = np.zeros((RES, RES), np.float32)
for p in plots:
    poly = np.round(plot_rect(p["c"], p["look"]) * PX).astype(np.int32)
    cv2.fillPoly(PM, [poly], 1); cv2.fillPoly(PH, [poly], p["h"] - 0.5)
# Marketplace lot (600 x 560 studs) at Tunnel Hill, entered from Market St via market_access
MKT_C = np.array([565.0, 500.2]); MKT_W, MKT_D = 600, 400
ma = [r for r in order if r["id"] == "market_access"][0]
MKT_Y = float(ma["h"][-1]) + 0.05
mw, md = MKT_W / 2 / SCALE, MKT_D / 2 / SCALE
mpoly = np.array([[MKT_C[0] - mw, MKT_C[1] - md], [MKT_C[0] + mw, MKT_C[1] - md],
                  [MKT_C[0] + mw, MKT_C[1] + md], [MKT_C[0] - mw, MKT_C[1] + md]])
cv2.fillPoly(PM, [np.round(mpoly * PX).astype(np.int32)], 1)
cv2.fillPoly(PH, [np.round(mpoly * PX).astype(np.int32)], MKT_Y - 0.5)
SCR_C, SCR_W, SCR_Y = np.array([850.0, 740.0]), 200.0, 15.0  # v4.18: Shinbaya Scramble plaza
sw = SCR_W / 2 / SCALE
cv2.fillPoly(PM, [np.round(np.array([[SCR_C[0] - sw, SCR_C[1] - sw], [SCR_C[0] + sw, SCR_C[1] - sw], [SCR_C[0] + sw, SCR_C[1] + sw], [SCR_C[0] - sw, SCR_C[1] + sw]]) * PX).astype(np.int32)], 1)
cv2.fillPoly(PH, [np.round(np.array([[SCR_C[0] - sw, SCR_C[1] - sw], [SCR_C[0] + sw, SCR_C[1] - sw], [SCR_C[0] + sw, SCR_C[1] + sw], [SCR_C[0] - sw, SCR_C[1] + sw]]) * PX).astype(np.int32)], SCR_Y - 0.5)
pd_, pl_ = cv2.distanceTransformWithLabels((1 - PM).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
ys, xs = np.nonzero(PM == 1); lut2 = np.zeros(pl_.max() + 1, np.float32); lut2[pl_[ys, xs]] = PH[ys, xs]
Pn = lut2[pl_]; s2 = np.clip(pd_ / 15.0, 0, 1); s2 = s2 * s2 * (3 - 2 * s2)
blend = (Pn * (1 - s2) + TER * s2).astype(np.float32)
keep = (M == 1) | water
TER = np.where(keep, TER, blend).astype(np.float32)
C_PLOT = PM.astype(bool)

def district_of(x, y, cls):
    if cls == "highway": return "Highway"
    if cls in ("pass", "skyline", "exit", "hillclimb") or y < 230 or np.hypot(x - 1035, y - 40) < 230: return "Mountains"
    Z = [("Shinbaya", 670, 560, 1030, 920), ("Kirigaoka", 770, 262, 1070, 515), ("Ginmon", 380, 770, 580, 920),
         ("Midtown", 488, 600, 646, 950), ("Docks", 1040, 560, 1110, 960), ("Kita", 330, 420, 480, 600),
         ("TekkoYard", 0, 920, 300, 1012), ("Farmland", 60, 600, 330, 920), ("Hanazono", 60, 180, 380, 500),
         ("Hanamori", 1070, 262, 1200, 615), ("Bamboo", 380, 240, 770, 430), ("Forest", 420, 940, 1200, 1200)]
    for nm, x0, y0, x1, y1 in Z:
        if x0 <= x < x1 and y0 <= y < y1: return nm
    return "Outskirts"
jpts = np.array(list(junc.values()), float) if "junc" in globals() else None
spawn_c = {}
for r in order:
    if r["mode"] != "ground" or r["cls"] in ("hillclimb", "ramp"): continue
    P, H = r["P"], r["h"]
    for k in range(10, len(P) - 10, 25):   # every ~400 studs
        t = P[k + 1] - P[k - 1]; t = t / np.hypot(*t); n = np.array([-t[1], t[0]])
        q = P[k] + n * (r["width"] / 4) / SCALE
        if any(np.hypot(*(p["c"] - q)) < 10 for p in plots): continue
        d = district_of(q[0], q[1], r["cls"])
        spawn_c.setdefault(d, []).append(dict(q=q, h=float(H[k]) + 1.5, look=t, kind=r["cls"]))
def fps(L, n):
    if not L: return []
    ch = [max(L, key=lambda c: np.hypot(*(c["q"] - 600)))]
    while len(ch) < min(n, len(L)):
        ch.append(max(L, key=lambda c: min(np.hypot(*(c["q"] - p["q"])) for p in ch)))
    return ch
N_PER = {"Kirigaoka": 6, "Shinbaya": 6, "Mountains": 6, "Highway": 5, "Ginmon": 4, "Midtown": 4, "Docks": 4}
car_spawns = []
for d, L in spawn_c.items():
    JX = [(470,215,170),(1000,250,180),(1112,256,150),(40,500,160),(200,740,160),(480,740,200),(262,500,160),(480,990,160),(630,1000,140)]
    L = [c for c in L if all(np.hypot(c["q"][0]-x, c["q"][1]-y) * SCALE > R for x, y, R in JX)]
    for c in fps(L, N_PER.get(d, 3)):
        X, Z = to_studs(*c["q"])
        car_spawns.append(dict(district=d, road_kind=c["kind"], pos=[r3(X), r3(c["h"]), r3(Z)],
                               look=[round(float(c["look"][0]), 4), 0, round(float(c["look"][1]), 4)]))
print("plots", len(plots), "car spawns", len(car_spawns))

# ---------------------------------------------------------------- materials (colormap)
MAT = {"Grass": (106, 127, 63), "LeafyGrass": (115, 132, 74), "Ground": (102, 92, 59), "Rock": (102, 108, 111),
       "Snow": (195, 199, 218), "Sand": (143, 126, 95), "Water": (12, 84, 92), "Pavement": (148, 148, 140),
       "Asphalt": (115, 123, 107), "Mud": (58, 46, 36), "Slate": (63, 127, 107), "Limestone": (206, 173, 148)}
C = np.zeros((RES, RES, 3), np.uint8); C[:] = MAT["Grass"]
def zone(polyd=None, rect=None, ell=None):
    m = np.zeros((RES, RES), np.uint8)
    if polyd: fill(m, poly_from_d(polyd))
    if rect: cv2.rectangle(m, (int(rect[0] * PX), int(rect[1] * PX)), (int(rect[2] * PX), int(rect[3] * PX)), 1, -1)
    if ell: cv2.ellipse(m, (int(ell[0] * PX), int(ell[1] * PX)), (int(ell[2] * PX), int(ell[3] * PX)), 0, 0, 360, 1, -1)
    return m.astype(bool)
sak1 = zone("M92,190 L345,190 L365,300 L345,465 L100,472 Z")
sak2 = zone("M420,950 L1200,950 L1200,1200 L800,1200 L760,1168 L560,1160 L560,1110 L420,1110 Z")
sak3 = zone(rect=(1072, 268, 1200, 615))
everg = zone("M0,150 L75,160 L85,420 L65,625 L0,625 Z")
bamboo = zone("M345,228 C450,258 560,262 640,250 S800,262 880,256 L880,272 C820,282 770,300 720,360 C670,410 560,422 480,396 C420,376 380,320 345,262 Z")
farm = zone(rect=(90, 625, 305, 915))
urban = zone(rect=(670, 560, 1030, 920)) | zone(rect=(770, 275, 1070, 515)) | zone(rect=(380, 770, 580, 920)) \
    | zone(rect=(488, 625, 640, 950)) | zone(rect=(345, 458, 473, 593)) | zone(rect=(305, 715, 378, 1000)) \
    | zone(rect=(355, 600, 470, 710)) | zone(rect=(1055, 596, 1100, 946)) | zone(rect=(0, 928, 300, 1010))
C[sak1 | sak2 | sak3] = MAT["LeafyGrass"]
C[everg] = MAT["Grass"]
C[bamboo] = MAT["LeafyGrass"]
C[farm] = MAT["Ground"]
slope = np.hypot(*np.gradient(cv2.GaussianBlur(TER, (0, 0), 2))) / 4.0
rocky = ((TER > hs(420)) & (slope > 0.35)) | (TER > hs(700))
C[rocky] = MAT["Rock"]
C[(TER > hs(900)) & (np.hypot(ux - 1035, uy - 40) < 140)] = MAT["Snow"]
C[urban] = MAT["Pavement"]
C[beach.astype(bool) & ~ocean.astype(bool)] = MAT["Sand"]
C[M == 1] = MAT["Asphalt"]
C[C_PLOT] = MAT["Pavement"]
C[water] = MAT["Water"]

# ---------------------------------------------------------------- write images
TER_T = np.where(_mask(KG_POLY.buffer(VERGE - 12).difference(_ribz.buffer(10).difference(KG_POLY.buffer(12)))), _PL - 6.0, TER).astype(np.float32)  # hidden under the tiles (top: plane - 0.3)
TER_T = np.where(_mask(KG_POLY.buffer(VERGE).difference(_ribz.buffer(2))), np.minimum(TER_T, _PL - 1.3), TER_T).astype(np.float32)
for p in plots:
    if p.get("kg"): TER_T = np.where(_mask(Polygon(_S(plot_rect(p["c"], p["look"]))).buffer(8)), np.minimum(TER_T, p["h"] - 4.0), TER_T).astype(np.float32)
norm = np.clip((TER_T - Y_MIN) / (Y_MAX - Y_MIN), 0, 1)
cv2.imwrite(f"{OUT}/heightmap_16bit.png", (norm * 65535).astype(np.uint16))
cv2.imwrite(f"{OUT}/heightmap_8bit.png", (norm * 255).round().astype(np.uint8))
cv2.imwrite(f"{OUT}/colormap.png", cv2.cvtColor(C, cv2.COLOR_RGB2BGR))
np.save(f"{OUT}/_ter.npy", TER_T)

# ---------------------------------------------------------------- roads.json + preview data
def r3(v): return round(float(v), 1)
roads_out = []
for r in order:
    pts = [[r3(x * SCALE - HALF), r3(h), r3(y * SCALE - HALF)] for (x, y), h in zip(r["P"], r["h"])]
    roads_out.append(dict(id=r["id"], name=r["name"], cls=r["cls"], mode=r["mode"], width=r["width"],
                          lanes=r["lanes"], max_grade=r["max_grade"],
                          achieved_grade=round(r["achieved_grade"], 3),
                          length_studs=round(plen(r["P"]) * SCALE),
                          **({"builder": "kirigaoka"} if r["id"].startswith("kg") else {}),
                          closed=bool(r["d"] and r["d"].strip().endswith("Z")),
                          points=pts))
_URB = [(670, 560, 1030, 920), (770, 275, 1070, 515), (380, 770, 580, 920), (488, 625, 640, 950), (345, 458, 473, 593),
        (305, 715, 378, 1000), (355, 600, 470, 710), (1055, 596, 1100, 946), (0, 928, 300, 1010)]
meta = dict(
    version="v4.23",
    street_zones=dict(note="Town street grids (studs, axis-aligned boxes x0,z0,x1,z1). A road sample inside one is a 'street': no guard rails there.",
                      boxes=[[r3(a * SCALE - HALF), r3(b * SCALE - HALF), r3(c * SCALE - HALF), r3(d * SCALE - HALF)] for a, b, c, d in _URB]),
    note="Generated from Car Game Road Plan v3 / Junction Plan v1. Points are road centrelines (X, Y, Z) in studs every ~16 studs; Y is the road surface height.",
    coords=f"Studio X = x*{SCALE:.5f}-{HALF:.0f}, Z = y*{SCALE:.5f}-{HALF:.0f} from plan units; north = -Z; map spans -{HALF:.0f}..{HALF:.0f} on X and Z (9,500 x 9,500 studs).",
    modes={"ground": "on terrain (terrain already flattened to match)", "elevated": "deck on pillars; terrain untouched",
           "bridge": "deck over water/valley", "tunnel": "below terrain; needs a tunnel box + portals"},
    grade_separations=dict(note="v4.14 (M2c): every planned junction is in the data. U2, U4, U5 need no structure (the roads do not cross).",
        U1="Kirigaoka Gate under the ring (built M2b2)", U6="Dockside under the ring (built M2b2)",
        U3="Sakura Coast Hwy dips 16 into a cut; Market St crosses on a short bridge (market_st_br1, raised 5); 4 slip ramps u3_nw/ne/sw/se to Market St",
        U7="Beach Rd dips 22 under the Sakura Coast Hwy, which crosses on a short deck (sakura_coast_br1); Sakura Forest Drive now leaves the highway 240 east of U7",
        IC1="Kagero Pass x spur: spur meets the pass (westbound) as before; ic1_ramp leaves the spur's east side and joins the pass eastbound (no loop: the spur ends at the pass, so nothing to cross)",
        IC2="Diamond: Central Ave extended east under the ring; ic2_n / ic2_s climb at 6% beside the ring's inner (east) side and merge onto the deck; signals at their foot",
        IC3="Minato Link ends at a split (+48); ic3_n / ic3_s descend at 6% onto East Hwy north and south (south ramp lands 110 north of Kaiko Bridge)"))
json.dump(dict(meta=meta, roads=roads_out), open(f"{OUT}/roads.json", "w"), separators=(",", ":"))

# ---------------------------------------------------------------- markers
def P3(x, y, lift=0):
    X, Z = to_studs(x, y); return [r3(X), r3(terrain_at(x, y, TER) + lift), r3(Z)]
homes = {
    "R1": [(239,533),(239,563),(311,537),(311,567),(275,585)],
    "R2": [(820,330),(840,330),(860,330),(830,365),(870,365)],
    "R3": [(960,430),(985,430),(1010,430),(970,465),(1005,465)],
    "R4": [(123,527),(123,547),(147,527),(147,547),(135,579)],
    "R5": [(538,1017),(554,1017),(572,1017),(514,1020),(602,1017)],
    "R6": [(989,1017),(1005,1021),(1021,1017),(961,1035),(1044,1033)],
    "R7": [(420,369),(446,369),(420,399),(446,399),(393,401)],
}
junc = {"RB1":(40,500),"RB2":(200,740),"RB3":(480,740),"RB4":(470,215),"RB5":(1000,250),"HC":(1112,256),"RB6":(262,500),"RB7":(480,990),
        "IC1":(700,226),"IC2":(648,740),"IC3":(1160,580),"X1":(630,1000),
        "U1":(850,538),"U2":(1078,566),"U3":(480,1105),"U4":(648,845),"U5":(648,620),"U6":(1052,700),"U7":(630,1105),
        "B1":(1160,780),"B2":(480,104),"B3":(100,176),"B4":(182,259),
        "J1":(330,215),"J2":(200,1060),"J3":(760,1105),"J4":(990,1105),"J5":(1078,1105),"J6":(1160,300),"J7":(200,500),"J8":(200,845),
        "K1":(935,148),"K2":(760,90),"K4":(395,104),"SUMMIT":(1030,108),"SHRINE":(135,178)}
race_starts = {"tunnel_sprint":(560,450),"core_nw":(700,600),"hidden_alleys":(1000,830),"forest_sprint":(700,1040),
               "coast_west":(300,1060),"hakuren_hillclimb":(1000,250),"nagamichi_north":(40,300)}
circuits = ["kagero_pass", "central_circuit", "lake_loop", "ridge_circuit", "skyline_mid",
            "outer_loop: nagamichi>sakura_coast>sakura_coast_br1>sakura_coast_2>east_hwy_s>kaiko_bridge>east_hwy_n>hakuren_rd>kagero_pass>shrine_rd"]
def height_at_road_end(d_):
    for q in order:
        if q["id"] == d_["road"] or q["id"].startswith(d_["road"] + "_"):
            P = q["P"]; k = int(np.hypot(P[:, 0] - d_["xy"][0], P[:, 1] - d_["xy"][1]).argmin())
            if np.hypot(*(P[k] - np.array(d_["xy"]))) * SCALE < 20: return float(q["h"][k])
    return float(terrain_at(d_["xy"][0], d_["xy"][1], TER))
road_height = {}
# v4.19: Scramble Ring (owner, 21 Dec): elevated roundabout over the scramble, open sky over the square, parking balcony on the inner edge
def _scr_ring_mark():
    from shapely.geometry import LineString, Point, box
    from shapely.ops import unary_union
    cx, cz = to_studs(*SCR_C); cx, cz = float(cx), float(cz)
    gl = []
    for q in done:
        if q["mode"] == "elevated" or len(q["P"]) < 2: continue
        xs = [to_studs(x, y) for x, y in q["P"]]
        gl.append(LineString([(float(a), float(b)) for a, b in xs]).buffer(q["width"] / 2 + 6))
    G = unary_union(gl).union(box(cx - 110, cz - 110, cx + 110, cz + 110))
    spots = []
    for rad in (175.0, 229.0):
        for a in range(0, 360, 2):
            x, z = cx + rad * np.cos(np.radians(a)), cz + rad * np.sin(np.radians(a))
            if Point(x, z).buffer(8).intersects(G): continue
            if all(np.hypot(x - p[0], z - p[2]) > 70 for p in spots): spots.append([r3(x), 15.0, r3(z)])
    return dict(center=[r3(cx), 75.0, r3(cz)], deck_top=75.0, road="scr_ring",
                drive_radius=[189.0, 239.0], balcony_radius=[165.0, 189.0], balcony_top=75.0,
                arms=["ring_cross (north)", "ring_cross_s (south)"],
                pillar_spots=spots,
                railing=dict(where=["balcony inner edge (r 165, over the square)", "drive outer edge (r 239)"],
                             kerb=[2.5, 2.0], glass_height=8.0, glass_thickness=1.0,
                             crash_wall=dict(height=40.0, thickness=6.0, transparency=1.0, note="invisible, CanCollide, Anchored: a car at any speed cannot clear or pass through it")),
                note="v4.19 (owner, 21 Dec): the expressway no longer crosses the square. Ring Cross splits into a one-way elevated roundabout (3 lanes; direction matches the expressway lane arrows: clockwise from above if traffic keeps left) at deck 75 (60 over the square). Inner 24 studs = parking balcony facing the square, separated from the lanes by a painted line, head-in bays about 12 wide. Pillars only at pillar_spots (y = ground); never on the square or any street. Nothing inside r 165 above the square.")
SCR_RING_MARK = _scr_ring_mark()
# v4.20: R2 / R3 homes move onto real Kirigaoka streets (beside the road, clear of every other road, plot and green)
def _beside(x, y, taken):
    best = None
    for r in kg_roads:
        for k in range(2, len(r["P"]) - 2):
            t = r["P"][k + 1] - r["P"][k - 1]; t = t / max(np.hypot(*t), 1e-9); n = np.array([-t[1], t[0]])
            for sd_ in (1, -1):
                q = r["P"][k] + n * sd_ * (r["width"] / 2 + 14) / SCALE
                d0 = np.hypot(*(q - (x, y)))
                if best is not None and d0 >= best[0]: continue
                if any(np.hypot(*(q - p)) * SCALE < 40 for p in taken): continue
                if any(np.hypot(*(o["P"] - q).T).min() * SCALE < o["width"] / 2 + 8 for o in order if o["mode"] != "tunnel"): continue
                if any(np.hypot(*(q - p["c"])) * SCALE < 95 for p in plots): continue
                if any(cv2.pointPolygonTest(g, (float(q[0]), float(q[1])), False) >= 0 for g in KG_GREEN): continue
                best = (d0, q)
    return best[1]
_taken = []
for _a in ("R2", "R3"):
    for _i, (x, y) in enumerate(homes[_a]):
        q = _beside(x, y, _taken); _taken.append(q); homes[_a][_i] = (float(q[0]), float(q[1]))
def _green(P): return [[r3(to_studs(x, y)[0]), r3(terrain_at(x, y, TER)), r3(to_studs(x, y)[1])] for x, y in P]
markers = dict(
    note="Heights are terrain height after road flattening. v4.20: R2/R3 are on real Kirigaoka streets.",
    spawns=[dict(area=a, home=i + 1, pos=P3(x, y, 1)) for a, L in homes.items() for i, (x, y) in enumerate(L)],
    dealership_plots=[dict(id=p["id"], district=district_of(p["c"][0], p["c"][1], "local"), size=[PLOT_W, 1, PLOT_D],
                           pos=[r3(to_studs(*p["c"])[0]), r3(p["h"]), r3(to_studs(*p["c"])[1])],
                           look=[round(float(p["look"][0]), 4), 0, round(float(p["look"][1]), 4)], road=p["road"]) for p in plots],
    dealership_plots_after_osm=pending_plots,
    scramble_plaza=dict(center=[r3(to_studs(*SCR_C)[0]), SCR_Y, r3(to_studs(*SCR_C)[1])], size=[SCR_W, SCR_W],
                        note="v4.18 (owner, 21 Dec): Shinbaya Scramble at life size (about 56 m) for car meets. One level paved square, top = center.Y, axis-aligned; every road inside it is level at that height. Zebra stripes on all 4 arms and both diagonals; no pillar, pole or prop inside it."),
    scramble_ring=SCR_RING_MARK,
    kirigaoka=dict(park=dict(name="Sakura Park", polygons=[_green(p) for p in _kgd["parks"]]),
                   temples=[_green(p) for p in _kgd["temples"]],
                   note="v4.20: open green spaces, points are ground-level corners (studs) in order. Cars do not drive into them."),
    marketplace=dict(center=[r3(to_studs(*MKT_C)[0]), r3(MKT_Y), r3(to_studs(*MKT_C)[1])], size=[MKT_W, MKT_D],
                     entrance_from="market_access (west edge, from Market St)",
                     note="workspace.Marketplace is rebuilt here by tools/BuildMarketplace.luau with CENTER/LOT_TOP set to these values; ground already flattened to center.Y - 0.05"),
    dealership_note="Marker = DealershipPlot (attrs PlotId, District), CFrame.lookAt(pos, pos + look): plot-local -Z faces the road. Ground under each plot is flattened to pos.Y - 0.05.",
    car_spawn_points=car_spawns,
    car_spawn_note="Marker = CarSpawnPoint 8x1x16 (attrs District, RoadKind), CFrame.lookAt(pos, pos + look).",
    signals=[dict(id=k, pos=[r3(to_studs(x, y)[0]), r3(height_at_road_end(dict(road=rd, xy=(x, y)))), r3(to_studs(x, y)[1])], roads=rr)
             for k, (x, y), rd, rr in [("IC2_foot", (655.7, 740), "central_ave", ["central_ave", "ic2_n", "ic2_s"]),
                                        ("U3_north", (473.94,1065.98), "market_st", ["market_st", "u3_nw", "u3_ne"]),
                                        ("U3_south", (480, 1145), "market_st_2", ["market_st_2", "u3_sw", "u3_se"]),
                                        ("Shinbaya_Scramble", (850.0, 740.0), "sb_000", []),
                                        ("Ginmon_Crossing", (480.00, 795.03), "ginmon_dori", ["market_st", "ginmon_dori"])]],
    signals_note="v4.14: signal-controlled junctions (M2c): traffic-light poles on each approach, stop lines. Visual only for now. v4.16: Ginmon_Crossing is a scramble crossing (zebra stripes on all four sides plus both diagonals).",
    junctions={k: P3(x, y) for k, (x, y) in junc.items()},
    race_starts={k: P3(x, y, 1) for k, (x, y) in race_starts.items()},
    race_routes=circuits,
    dead_ends=[dict(road=d_["road"], kind=d_["kind"], width=d_["width"],
                    pos=[r3(to_studs(*d_["xy"])[0]), r3(height_at_road_end(d_)), r3(to_studs(*d_["xy"])[1])],
                    look=[r3(d_["out"][0]), 0, r3(d_["out"][1])]) for d_ in DEAD_ENDS],
    waterfall=dict(name="Ryusei Falls", top=[r3(to_studs(*WF_C)[0]), r3(WF_TOP), r3(to_studs(WF_C[0], WF_C[1] - 5.5)[1])],
                   bottom=[r3(to_studs(*WF_C)[0]), r3(WF_POOL), r3(to_studs(*WF_C)[1])], width=36,
                   note="Cliff lip at top (north side of the plunge pool); falls face south into the pool.",
                   spring=[r3(to_studs(*SPRING_C)[0]), r3(SPRING_Y), r3(to_studs(*SPRING_C)[1])],
                   stream=[[r3(to_studs(x_, y_)[0]), r3(b_), r3(to_studs(x_, y_)[1])] for x_, y_, b_ in STREAM_PTS],
                   stream_note="Spring pool at the top of the western range; a narrow stream (about 16 studs wide) runs down to the falls lip. Points: bed height, downstream order."))
# v4.12: the hill-climb race starts on the hill climb itself, 40 studs past the HC platform (was on RB5's island)
_hc = next(q for q in order if q["id"] == "hill_climb"); _d = np.hypot(_hc["P"][:, 0] - 1112, _hc["P"][:, 1] - 256) * SCALE
_k = int(np.argmax(_d > 160)); _X, _Z = to_studs(*_hc["P"][_k])
markers["race_starts"]["hakuren_hillclimb"] = [r3(_X), r3(_hc["h"][_k] + 1), r3(_Z)]
json.dump(markers, open(f"{OUT}/markers.json", "w"), indent=1)

# ---------------------------------------------------------------- report
rep = []
for r in order:
    rep.append((r["id"], r["mode"], r["cls"], round(plen(r["P"]) * SCALE), r["max_grade"], round(r["achieved_grade"], 3),
                round(float(r["h"].min())), round(float(r["h"].max())), round(r["clearance_min_final"]), r.get("legs", ""), r.get("amp_used", "")))
json.dump(rep, open(f"{OUT}/_report.json", "w"))
for row in rep: print(row)
print("terrain min/max", float(TER.min()), float(TER.max()))
print("total road length studs", sum(x[3] for x in rep))

# ---------------------------------------------------------------- v4.22: kirigaoka.json for BuildKirigaoka.luau
import shapely
_roadz = [r for r in order if r["id"].startswith("kg_")]
_area = unary_union([LineString(_S(r["P"])).buffer(r["width"] / 2) for r in _roadz])
_plotp = [Polygon(_S(plot_rect(p["c"], p["look"]))) for p in plots if p.get("kg")]
def _padq(p, x0, x1, z0, z1):  # plot-local rectangle in studs (x right, z back; the road is at -z)
    c_, l_ = _S(p["c"]), np.asarray(p["look"], float); l_ = l_ / np.hypot(*l_); r_ = np.array([-l_[1], l_[0]])
    return Polygon([c_ + r_ * a - l_ * b for a, b in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))])
_kgpl = [p for p in plots if p.get("kg")]
_hole = unary_union([_padq(p, -PLOT_W / 2, PLOT_W / 2, -PLOT_D / 2, PLOT_D / 2) for p in _kgpl] + [_padq(p, 18.5, 41.5, -PLOT_D / 2 - 12, -PLOT_D / 2 + 1) for p in _kgpl]); _in = KG_POLY.buffer(12)
tiles = []
def _tile(x0, z0, x1, z1):
    b = sbox(x0, z0, x1, z1); need = b.intersection(KG_POLY)
    if need.is_empty or need.area < 1: return
    if _in.contains(b) and not b.intersects(_hole) and max(x1 - x0, z1 - z0) <= 480: tiles.append([round(v, 2) for v in ((x0 + x1) / 2, (z0 + z1) / 2, x1 - x0, z1 - z0)]); return
    if max(x1 - x0, z1 - z0) <= 31: return
    if x1 - x0 > z1 - z0: m = (x0 + x1) / 2; _tile(x0, z0, m, z1); _tile(m, z0, x1, z1)
    else: m = (z0 + z1) / 2; _tile(x0, z0, x1, m); _tile(x0, m, x1, z1)
_tile(*KG_POLY.bounds)
over = []
def _tris(g, mat, tol=0.3, least=1.0):
    out = []
    for q in (g.geoms if hasattr(g, "geoms") else [g]):
        if q.geom_type != "Polygon" or q.area < least: continue
        q = q.simplify(tol)
        if q.geom_type == "Polygon" and q.is_valid and q.area >= least: out += [[round(v, 3) for c_ in list(t.exterior.coords)[:3] for v in c_] for t in shapely.constrained_delaunay_triangles(q).geoms if t.area > 0.05]
    if out: over.append(dict(mat=mat, tris=out))
    return out
_tilez = unary_union([sbox(t[0] - t[2] / 2, t[1] - t[3] / 2, t[0] + t[2] / 2, t[1] + t[3] / 2) for t in tiles])
_oldz = unary_union([LineString(_S(r["P"])).buffer(r["width"] / 2 + 3, cap_style="flat") for r in order if r["mode"] == "ground" and not r["id"].startswith("kg")])
_tris(KG_POLY.buffer(12).difference(_tilez).difference(_hole), "Pavement", 0.0)
_tris(KG_POLY.buffer(VERGE).difference(KG_POLY.buffer(11.9)).difference(_ribz.buffer(3)).difference(_oldz), "Pavement", 0.2, 8.0)
# corners where streets meet: the paved area is closed with a 14 radius (rounded kerbs, no slivers of ground between two streets)
def _raw(r):
    L_ = np.array(_ln[r["id"]].coords); w_ = r["width"] / 2; caps_ = _caps(r); g = [LineString(L_[k:k + 2]).buffer(w_, cap_style="flat") for k in range(len(L_) - 1)]
    return unary_union(g + [Point(L_[k]).buffer(w_) for k in range(len(L_)) if 0 < k < len(L_) - 1 or caps_[0 if k == 0 else 1]])
_ln = {r["id"]: LineString(_S(r["P"])).simplify(0.4) for r in _roadz}
def _caps(r):
    oth = unary_union([_ln[o["id"]].buffer(o["width"] / 2 - 1) for o in _roadz if o is not r]); return [int(not oth.contains(Point(_ln[r["id"]].coords[e]))) for e in (0, -1)]
_buf = {r["id"]: _ln[r["id"]].buffer(r["width"] / 2 + 0.3, cap_style="flat") for r in _roadz}
_ntrim = _nround = 0; KG_CAP = {}
for r in sorted(_roadz, key=lambda r: r["width"]):  # no square end may stick out past the street it ends on
    if r["id"] == "kg_000": continue
    oth = unary_union([_buf[o["id"]] for o in _roadz if o is not r]); c0 = _ln[r["id"]]
    for e in (0, -1):
        if _caps(r)[e]: continue
        c = c0; good = False
        for _ in range(16):
            Q = np.array(c.coords); a_, b_ = (Q[0], Q[1]) if e == 0 else (Q[-1], Q[-2]); t_ = (b_ - a_) / np.hypot(*(b_ - a_)); n_ = np.array([-t_[1], t_[0]]) * r["width"] / 2
            if all(oth.contains(Point(a_ + n_ * f_)) for f_ in (1, -1)): good = True; break
            if c.length < 40 or not oth.contains(Point(a_)): break
            c = shapely.ops.substring(c, 3, c.length) if e == 0 else shapely.ops.substring(c, 0, c.length - 3)
        if good: _ntrim += c is not c0; c0 = c
        else: KG_CAP[(r["id"], e)] = 1; _nround += 1  # two streets that end on each other: a round end
    _ln[r["id"]] = c0; _buf[r["id"]] = c0.buffer(r["width"] / 2 + 0.3, cap_style="flat")
_caps0 = _caps
def _caps(r): return [int(v or KG_CAP.get((r["id"], e), 0)) for v, e in zip(_caps0(r), (0, -1))]
_paved = unary_union([_raw(r) for r in _roadz]); _clos = _paved.buffer(14, quad_segs=2).buffer(-14, quad_segs=2)
_fill = _clos.difference(_paved.buffer(-0.4)).intersection(KG_POLY.buffer(14)).difference(_hole.buffer(1)).buffer(-0.35).buffer(0.35, join_style="mitre")
print("KG CORNERS trimmed", _ntrim, "rounded", _nround, "fill area", round(_fill.area), "wedge triangles", len(_tris(_fill, "Street", 0.15, 1.5)), "stick-outs left", round(sum(g.area for g in getattr(_paved.difference(_paved.buffer(-9).buffer(9.5)), "geoms", []) if g.area > 12)))
walls = []  # where the ground is above a lot: a wall from the lot up to it, in 10-stud pieces (none across the driveway)
for p in _kgpl:
    W2, D2 = PLOT_W / 2, PLOT_D / 2
    for sd in range(4):
        n_ = 11 if sd < 2 else 12
        for k in range(n_):
            a_, b_ = (-W2 + PLOT_W * k / n_, -W2 + PLOT_W * (k + 1) / n_) if sd < 2 else (-D2 + PLOT_D * k / n_, -D2 + PLOT_D * (k + 1) / n_)
            if sd == 0 and b_ > 17 and a_ < 43: continue
            q0, q1 = [np.array(_padq(p, x_, x_, z_, z_).exterior.coords[0]) for x_, z_ in (((a_, -D2), (b_, -D2)) if sd == 0 else ((a_, D2), (b_, D2)) if sd == 1 else ((-W2, a_), (-W2, b_)) if sd == 2 else ((W2, a_), (W2, b_)))]
            top_ = max(float(kg_plane(*q0)), float(kg_plane(*q1))) + 0.2
            if top_ > p["h"] + 0.4: walls.append([round(float(v), 2) for v in (q0[0], q0[1], q1[0], q1[1], p["h"] - 1.0, top_ + 1.0)])
for mat, polys in (("Grass", _kgd["parks"]), ("Cobblestone", _kgd["temples"])):
    for p in polys:
        g = Polygon(_S(p)).buffer(0).intersection(KG_POLY).difference(_hole).simplify(2)
        for q in (g.geoms if hasattr(g, "geoms") else [g]):
            if q.geom_type != "Polygon" or q.area < 400: continue
            over.append(dict(mat=mat, tris=[[round(v, 2) for c_ in list(t.exterior.coords)[:3] for v in c_] for t in shapely.constrained_delaunay_triangles(q).geoms]))
kj = dict(version="v4.23", plane=dict(gx=float(KG_C[0]), gz=float(KG_C[1]), y=float(KG_C[2]), x0=2533, z0=-1623),
          roads=[dict(id=r["id"], name=r["name"], cls=r["cls"], w=r["width"], caps=_caps(r), pts=[[round(v, 2) for v in c_] for c_ in _ln[r["id"]].coords]) for r in _roadz],
          ribbons=[dict(id=rb["id"], w=rb["width"], secs=[[round(v, 3) for q in row for v in q] for row in rb["secs"]]) for rb in KG_RIB],
          tiles=tiles, overlays=over, walls=walls, box=[round(v, 1) for v in KG_POLY.buffer(40).bounds])
json.dump(kj, open(f"{OUT}/kirigaoka.json", "w"), separators=(",", ":"))
print("KG JSON roads", len(kj["roads"]), "segments", sum(len(r["pts"]) - 1 for r in kj["roads"]), "tiles", len(tiles), "tris", sum(len(o["tris"]) for o in over), "ribbon sections", sum(len(r["secs"]) for r in kj["ribbons"]))

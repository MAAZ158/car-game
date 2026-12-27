# Kita_Bath_Sheet: tiles, water, painted wall, lockers. Only the room of Kita_BathHouse uses it; Kita_Sheet has no space for tiles.
from kita import *
def bath_sheet():
    s = Sheet("Kita_Bath_Sheet"); X = lambda h: np.mgrid[0:h, 0:G]; n = lambda h, a, b, k: soft(G, h, a, b, k); C = lambda c: np.array(c)[None, None, :]
    def mix(c, d, k): k = np.clip(k, 0, 1)[..., None]; return c*(1-k)+C(d)*k
    def tiles(h, c, k, var=.10, grout=.62, px=16):
        y, x = X(h); g = (x % px < 1) | (y % px < 1); r = np.random.RandomState(k).rand(h//px+1, G//px)[y//px, x//px]; e = np.where((x % px == 1) | (y % px == px-1), 1.05, 1); a = C(c)*((1-var/2+var*r)*(.94+.10*n(h, 30, 4, k+1))*e)[..., None]; return np.where(g[..., None], C(c)*grout, a), np.where(g, .2, .7)
    a, hh = tiles(240, (.850, .845, .775), 1); y, x = X(240); t, _ = tiles(240, (.330, .520, .510), 2, .22); a = np.where((y >= 224)[..., None], t, a); a = mix(a, (.62, .55, .42), np.clip((n(240, 40, 3, 5)-.70)*1.4, 0, .22)*(y < 224)); s.strip("b_wall", 240, 9.6, a, .30, 0, hh, .40)      # 14 rows of tiles .15 m, a green row on top: 2.25 m
    a, hh = tiles(128, (.755, .690, .560), 7, .20, .68); s.strip("b_floor", 128, 12.8, a, .45, 0, hh, .33)
    a, hh = tiles(48, (.660, .735, .680), 9, .20, .70); s.strip("b_side", 48, 9.6, a, .28, 0, hh, .38)
    y, x = X(64); g = .6*n(64, 14, 30, 11)+.4*n(64, 60, 60, 12); a = C((.400, .275, .180))*((.72+.5*g)*np.where(y % 16 < 1.5, .5, 1))[..., None]; s.strip("b_ceil", 64, 8., a, .8, 0, np.where(y % 16 < 1.5, .2, .6), .26)
    a = C((.430, .290, .185))*(.74+.46*(.6*n(48, 14, 24, 15)+.4*n(48, 50, 48, 16)))[..., None]; s.strip("b_wood", 48, 6., a, .7, 0, .5, .28)
    a = C((.900, .815, .665))*(.88+.14*n(64, 14, 2, 19))[..., None]; a = mix(a, (.60, .50, .37), np.clip((n(64, 26, 3, 21)-.66)*1.3, 0, .28)); s.strip("b_plaster", 64, 9., a, .9, 0, .5, .36)
    y, x = X(48); b = (x % 32 < 4) | (y < 4) | (y > 43); s.strip("b_pane", 48, 8., np.where(b[..., None], C((.36, .25, .165)), C((1., .945, .820))*(.90+.10*n(48, 20, 2, 23))[..., None]), .6, 0, np.where(b, .8, .3), np.where(b, .22, 1.)); assert s.y == 384
    def area(key, x0, w, h, a, r, e): q = np.s_[192:192+h, x0:x0+w]; s.px[q] = np.clip(a, 0, 1); s.r[q] = r; s.e[q] = e; REG[key] = (s.name, x0, 192, w, h, -1)
    # ---- painted wall on tiles: a green hill with a pale top over a lake, rocks and pines
    H, W = 192, 512; y, x = np.mgrid[0:H, 0:W]; N = lambda a, b, k: soft(W, H, a, b, k); v = y/H; a = C((.780, .860, .850))*(1-.10*v)[..., None]+.05*N(6, 3, 31)[..., None]
    a = mix(a, (.95, .94, .88), np.clip((N(7, 5, 33)-.56)*3.2, 0, .8)*(v > .55)); far = 78+13*np.sin(x/37.)+8*np.sin(x/15.+1); a = mix(a, (.520, .660, .680), (y < far)*.85)
    top = 172-np.abs(x-318)**1.06*.62+5*np.sin(x/9.); hill = y < np.maximum(top, 0); a = mix(a, (.300, .470, .420), hill*1.); a = mix(a, (.420, .570, .450), hill*np.clip((N(26, 9, 35)-.45)*3, 0, .8)); snow = hill & (y > 134+9*np.sin(x/7.)+6*np.sin(x/3.1)); a = mix(a, (.950, .950, .910), snow*.95)
    lake = y < 58; a = mix(a, (.360, .600, .640), lake*1.); a = mix(a, (.800, .890, .860), lake*np.clip((N(9, 40, 37)-.60)*4, 0, .75))
    for cx, w, h, k in ((40, 62, 60, 1), (118, 40, 34, 2), (468, 58, 66, 3), (402, 30, 26, 4)):
        q = (np.abs(x-cx)/w)**2.4+((y-2)/h)**2 < 1+.25*(N(24, 14, 40+k)-.5); a = mix(a, (.470, .400, .330), q*1.); a = mix(a, (.250, .220, .200), q*np.clip((N(34, 16, 44+k)-.5)*4, 0, .8))
    for cx, base, h in ((36, 56, 78), (66, 44, 54), (462, 62, 80), (490, 50, 58), (438, 44, 46)):
        a = mix(a, (.260, .180, .130), (np.abs(x-cx-3*np.sin(y/11.)) < 2.2) & (y > base-8) & (y < base+h))
        for j in range(4): d = 1-j*.20; a = mix(a, (.150, .330, .240), (((x-cx-(8 if j % 2 else -7)*d)/(24*d))**2+((y-base-h*(.42+.19*j))/7.5)**2 < 1)*.95)
    g = (x % 16 < 1) | (y % 16 < 1); a = a*np.where(g, .84, 1)[..., None]; e = (x < 5) | (x > W-6) | (y < 5) | (y > H-6); a = np.where(e[..., None], C((.30, .47, .46)), a); area("b_mural", 0, W, H, a, .35, .46)
    W = 256; y, x = np.mgrid[0:H, 0:W]; N = lambda a, b, k: soft(W, H, a, b, k); d = np.minimum(np.minimum(x, W-1-x), np.minimum(y, H-1-y))/40; r = np.clip(1-np.abs(N(9, 7, 51)-.5)*16, 0, 1)+.6*np.clip(1-np.abs(N(17, 13, 53)-.5)*20, 0, 1)
    a = C((.330, .625, .610))*(.80+.20*np.clip(1-d, 0, 1)+.10*N(5, 4, 55))[..., None]; a = mix(a, (.800, .930, .890), r*.42); area("b_water", 512, W, H, a, .08, .50)      # ripples, lighter at the edge
    # ---- lockers, small things
    y, x = np.mgrid[0:64, 0:64]; wd = lambda c, k: C(c)*(.78+.40*soft(64, 64, 14, 3, k))[..., None]; e = np.minimum(np.minimum(x, 63-x), np.minimum(y, 63-y))
    a = wd((.560, .350, .205), 61); a = np.where((e < 3)[..., None], a*.62, a); a = np.where(((e >= 10) & (e < 12))[..., None], a*.55, a); a = np.where(((e == 12) | (e == 9))[..., None], a*1.18, a); a = np.where(((np.abs(x-32) < 8) & (np.abs(y-46) < 4))[..., None], C((.86, .80, .62)), a); s.flat("b_locker", None, .55, 0, .32, 64, np.clip(a, 0, 1))      # door with a sunk panel and an empty number plate
    a = wd((.480, .300, .180), 63); s.flat("b_shoe", None, .55, 0, .32, 64, np.where((e < 4)[..., None], a*.45, np.where(((np.abs(x-32) < 5) & (np.abs(y-34) < 9))[..., None], C((.74, .60, .34)), a)))      # shoe locker with a wooden key tag
    a = wd((.560, .380, .240), 65); s.flat("b_slat", None, .7, 0, .30, 64, np.where((x % 8 < 2)[..., None], a*.35, a)); hoop = (np.abs(y-14) < 3) | (np.abs(y-48) < 3); a = wd((.780, .580, .340), 67); a = np.where((x % 8 < 1)[..., None], a*.66, a); s.flat("b_bucket", None, .6, 0, .33, 64, np.where(hoop[..., None], C((.72, .60, .36))*np.where(np.abs(y-14) < 3, .8, .8)[..., None], a))
    s.flat("b_mirror", None, .1, .1, .42, 64, C((.700, .760, .750))*(.80+.22*np.clip((x*.6+y)/100, 0, 1)+.09*(np.abs(x+y*.7-60) < 7)+.05*(np.abs(x+y*.7-76) < 3))[..., None]); a = C((.880, .900, .860))*(1-.0*x)[..., None]; q = np.hypot(x-31.5, y-31.5); s.flat("b_drain", None, .2, .2, .30, 64, np.where((q < 9)[..., None], C((.35, .37, .37)), np.where((q < 13)[..., None], C((.72, .74, .74)), a)))
    a = wd((.420, .270, .165), 69); s.flat("b_door", None, .6, 0, .30, 64, np.where(((x > 10) & (x < 53) & (y > 26) & (y < 57))[..., None], np.where((np.abs(x-31.5) < 1.5)[..., None], a, C((.93, .90, .78))), np.where((e < 3)[..., None], a*.6, a)))
    for k, c, r, m, g in (("b_glaze", (112, 158, 152), .22, 0, .40), ("b_white", (232, 232, 222), .22, 0, .42), ("b_shade", (184, 192, 184), .3, 0, .34), ("b_chrome", (190, 196, 198), .2, .3, .36), ("b_dark", (44, 34, 28), .8, 0, .10), ("b_brass", (186, 146, 78), .3, .2, .34), ("b_hot", (196, 62, 48), .4, 0, .40), ("b_cold", (52, 98, 158), .4, 0, .40), ("b_amber", (206, 140, 62), .35, 0, .38), ("b_green", (92, 128, 88), .35, 0, .36), ("b_cream", (228, 214, 184), .5, 0, .38), ("b_stone", (138, 134, 124), .9, 0, .28), ("b_steelgrey", (128, 124, 118), .6, 0, .28), ("b_wash", (208, 236, 228), .1, 0, .55)): s.flat(k, c, r, m, g)
    s.write(.35); return s

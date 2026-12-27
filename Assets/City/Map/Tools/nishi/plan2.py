# Nishi, second plan: streets, lanes and building outlines after a real Tokyo neighbourhood (data: (c) OpenStreetMap contributors, ODbL), fitted to the streets that exist in the map.
import json,math,random
import numpy as np, cairocffi as c
from shapely.geometry import *
from shapely.ops import unary_union
from shapely import affinity
random.seed(11);D='/home/claude/car-game/Assets/City/Map/Data/'
X0,X1,Z0,Z1=-2620,-1330,1000,3215;S=.86;PW=590
W,H=int((X1-X0)*S)+PW,int((Z1-Z0)*S);su=c.ImageSurface(c.FORMAT_RGB24,W,H);g=c.Context(su)
R_=json.load(open(D+'roads.json'))['roads'];gl={r['id']:[(a[0],a[-1]) for a in r['points']] for r in R_}
n1=np.array(sorted([(z,x) for x,z in gl['nishi_1']]))
fz=lambda z:float(np.interp(z,[-200,-36,57,339,470,560],[480,1150,1528,2612,3125,3480]))
def M(x,z): Z=fz(z);return (float(np.interp(Z,n1[:,0],n1[:,1]))+(x+89)*3.57,Z)
def path(P,do):
    for p in getattr(P,'geoms',[P]):
        if p.geom_type!='Polygon' or p.is_empty: continue
        g.new_path()
        for rg in [p.exterior]+list(p.interiors):
            for i,(x,z) in enumerate(rg.coords): (g.line_to if i else g.move_to)((x-X0)*S,(z-Z0)*S)
            g.close_path()
        do()
def P(q,col,al=1,line=None,lw=1):
    def do():
        g.set_source_rgba(*[v/255 for v in col],al)
        if line: g.fill_preserve();g.set_source_rgb(*[v/255 for v in line]);g.set_line_width(lw);g.stroke()
        else: g.fill()
    path(q,do)
def spl(P,n=60):
    from scipy.interpolate import splprep,splev
    P=np.array(P,float)
    if len(P)<4: return [tuple(p) for p in P]
    t,_=splprep(P.T,s=0,k=3);return [tuple(p) for p in np.array(splev(np.linspace(0,1,n),t)).T]
L=lambda p,w:LineString(p).buffer(w/2,cap_style=2,join_style=1)
R=lambda x,z,w,d,a=0:affinity.rotate(box(x-w/2,z-d/2,x+w/2,z+d/2),a)
def blob(x,z,rx,rz,j=.16,n=11):
    p=[(x+rx*(1+random.uniform(-j,j))*math.cos(t),z+rz*(1+random.uniform(-j,j))*math.sin(t)) for t in np.linspace(0,6.283,n,endpoint=False)];return Polygon(spl(p+[p[0]],80)).buffer(0)
def dash(p,al=.5):
    g.new_path();[(g.line_to if i else g.move_to)((x-X0)*S,(z-Z0)*S) for i,(x,z) in enumerate(p)];g.set_dash([9,11]);g.set_line_width(1.2);g.set_source_rgba(1,1,1,al);g.stroke();g.set_dash([])
# ground
P(box(-9999,0,9999,9999),(110,134,82))
for _ in range(420): P(blob(random.uniform(X0,X1),random.uniform(Z0,Z1),random.uniform(14,60),random.uniform(12,50)),random.choice([(118,144,86),(102,126,76),(124,146,92)]),.35)
farm=box(-9999,1140,-2372,2465).difference(L(gl['farm_lane_s'],80))
P(farm,(126,112,70));z=1150
while z<2460:
    h=random.choice([46,70,96,60]);x=-2640
    while x<-2380:
        w=random.choice([90,130,170]);q=box(x+3,z+3,min(x+w,-2380)-3,z+h-3).intersection(farm);P(q,random.choice([(120,104,60),(134,122,72),(104,122,64),(142,132,82),(96,116,62)]))
        x+=w
    z+=h
exist=unary_union([L(p,next(r['width'] for r in R_ if r['id']==i)) for i,p in gl.items() if i!='ginmon_ug' and LineString(p).intersects(box(X0,Z0,X1,Z1))])
# river: the shape of the real one
rv=[(-93,-170),(-67,-171),(-42,-167),(-14,-166),(-3,-159),(2,-150),(3,-128),(9,-117),(21,-119),(60,-129),(96,-138)]
riv=spl([M(x,z+407) for x,z in rv],160);RL=LineString(riv);clipb=box(-2118,1500,-1500,2600);RW=RL.buffer(17).intersection(box(-2106,0,-1536,9999))
# new streets
st=[('Main lane',[(17,57),(17,64),(22,82),(26,110),(28,141),(28,194),(29,230),(29,282),(29,339)],36),
    ('Middle street',[(-89,128),(-30,137),(28,141),(60,143),(85,139)],42),
    ('south',[(26,339),(23,400),(21,440),(17,470)],36)]
la=[[(-89,92),(-60,95),(-31,96)],[(-55,57),(-51,70),(-32,72),(-31,96),(-30,133)],[(22,82),(55,87),(85,90)],[(-29,140),(-30,180),(-30,226)],[(-89,190),(-60,191),(-30,194),(-30,206),(-3,207),(28,208)],[(28,194),(60,196),(85,199)],[(28,214),(50,214),(68,216),(67,236),(85,240)],
    [(-89,28),(-68,44),(-46,37),(-38,30),(-38,-36)],[(-38,30),(-23,32),(17,33),(17,57)],[(17,33),(9,-36)],[(-29,339),(-29,365),(-29,400),(-29,470)],[(-29,365),(-48,366),(-52,420),(-87,424)],[(24,400),(-29,402)],[(29,300),(56,303),(85,300)]]
alley=LineString(gl['alley_n1'])
S2=[(spl([M(*q) for q in p],40),w) for _,p,w in st];LN=[spl([M(*q) for q in p],40) for p in la]
bank=[tuple(p) for p in np.array(LineString(riv).parallel_offset(36,'left',join_style=1).coords)] ; bank=[p for p in bank if -2112<p[0]<-1500]
if LineString(bank).centroid.y>RL.centroid.y: bank=[tuple(p) for p in np.array(LineString(riv).parallel_offset(36,'right',join_style=1).coords) if -2112<p[0]<-1500]
S2.append((bank,30))
new=unary_union([L(p,w) for p,w in S2]).difference(box(-9999,0,-2150,9999));lan=unary_union([L(p,23) for p in LN]).difference(box(-9999,0,-1512,1).union(LineString(gl['central_ave']).buffer(33)).union(LineString(gl['central_ave']).parallel_offset(330,'left' if LineString(gl['central_ave']).parallel_offset(330,'left').centroid.y<1100 else 'right').buffer(330,cap_style=2)))
roads=unary_union([exist,new,lan])
P(unary_union([exist.buffer(13),new.buffer(8)]),(168,164,156))
# river + banks
P(RW.buffer(9),(150,146,136));P(RW,(66,112,122));P(RL.buffer(9).intersection(RW),(86,138,144),.7)
P(lan,(112,106,100));P(new,(84,78,76));P(exist,(52,54,60))
for r in R_:
    if r['id']!='ginmon_ug' and r['width']>30: dash(gl[r['id']])
for p,w in S2: dash(p,.35)
for s in (LineString(S2[0][0]),LineString([M(-52,235),M(-52,262)]),LineString([M(62,245),M(60,300)])): # bridges
    q=s.intersection(RW.buffer(10))
    if not q.is_empty: b=q.buffer(20 if s.length>300 else 6,cap_style=2);P(b,(178,120,92) if s.length<300 else (96,90,88),1,(230,224,210),2)
free=box(X0,Z0,X1,Z1).difference(unary_union([roads.buffer(5),RW.buffer(10)]))
trees=[]
def tree(x,z,r=None,k=0):
    r=r or random.uniform(6,12);p=Point(x,z)
    if p.buffer(r*.6).intersects(solid) : return
    trees.append((x,z,r,k))
BL=[];solid=unary_union([roads,RW])
def B(q,col,h=6,roof=None,pr=None):
    global solid
    P(affinity.translate(q,h*.8,h),(14,16,20),.38);P(q,col,1,(38,34,34));BL.append(q)
    if roof:
        c_=np.array(q.minimum_rotated_rectangle.exterior.coords)[:4]
        if np.hypot(*(c_[1]-c_[0]))<np.hypot(*(c_[2]-c_[1])): c_=np.roll(c_,1,axis=0)
        a,b=(c_[0]+c_[3])/2,(c_[1]+c_[2])/2
        g.new_path();g.move_to((a[0]-X0)*S,(a[1]-Z0)*S);g.line_to((b[0]-X0)*S,(b[1]-Z0)*S);g.set_source_rgba(.08,.08,.1,.55);g.set_line_width(1.3);g.stroke()
CAR=[(206,60,50),(60,110,180),(230,190,70),(224,222,216),(40,40,46),(80,150,110),(230,120,50),(140,80,160),(180,184,190)]
def car(x,z,a):
    q=R(x,z,6.6,15,a);P(q,random.choice(CAR),1,(22,22,24),.6);P(R(x,z,5,5.5,a),(30,34,42))
def bays(x,z,n,a,fill=.65,gap=11.5):
    ux,uz=math.cos(math.radians(a)),math.sin(math.radians(a))
    for k in range(n):
        X,Z=x+ux*k*gap,z+uz*k*gap;P(R(X,Z,10,18,a),(98,96,96),1,(206,204,196),.7)
        if random.random()<fill: car(X,Z,a)
def pave(q,col=(122,118,112)): P(q.intersection(free),col)
def walk(p,w=6): P(L(spl(p,60),w).difference(unary_union([RW.buffer(9),roads.buffer(5)])),(206,192,158))
special=[]
# river park
park=Polygon([M(-86,247),M(-60,252),M(-20,250),M(4,262),M(6,290),M(4,331),M(-40,331),M(-86,330)]).intersection(free);P(park,(126,162,92))
for _ in range(40): p=M(random.uniform(-84,3),random.uniform(250,330));P(blob(*p,random.uniform(10,34),random.uniform(10,30)).intersection(park),(136,172,100),.6)
pond=blob(*M(-30,287),64,44,.22);P(pond.buffer(4),(170,160,130));P(pond,(78,132,140));P(blob(*M(-32,286),13,10),(120,152,88));special.append(park)
pf=Polygon([M(-83,295),M(-55,293),M(-53,325),M(-83,326)]);P(pf,(184,160,112));P(pf.buffer(-7),(118,152,84),1,(236,232,220),1.2);g.new_path();q=M(-69,310);g.arc((q[0]-X0)*S,(q[1]-Z0)*S,9,0,7);g.set_source_rgb(.93,.9,.86);g.stroke()
walk([M(-86,262),M(-66,268),M(-50,275),M(-46,300),M(-30,312),M(-10,305),M(4,300)]);walk([M(-52,258),M(-50,275),M(-28,266),M(-8,272),M(-4,290),M(-10,305),M(-16,331)]);walk([M(-50,300),M(-50,331)])
pg=blob(*M(-15,322),22,15);P(pg,(206,182,134));P(R(*M(-17,321),16,5,30),(214,84,70));P(R(*M(-12,324),6,12,10),(70,122,190))
# shrine grove
sh=blob(*M(68,185),66,44,.12).intersection(free);P(sh,(104,132,78));special.append(sh);walk([M(50,195),M(58,190),M(66,186)],8);B(R(*M(70,184),30,24,4),(104,112,118),7,1);P(R(*M(54,192.5),3,22,20),(196,62,48))
# allotments
al=Polygon([M(35,166),M(48,166),M(48,186),M(35,186)]).intersection(free);special.append(al);P(al,(140,124,82))
for k in range(8): P(R(M(41.5,0)[0],M(0,167.6+k*2.4)[1],38,5),random.choice([(98,132,64),(126,152,74),(84,112,58),(160,140,70)]))
# car wash, parts mall in the north
mall=Polygon([M(36,-22),M(83,-16),M(82,24),M(36,20)]).intersection(free);special.append(mall);pave(mall);B(R(*M(63,-1),150,84,5),(98,106,118),9);bays(M(46,-6)[0],M(0,-6)[1],11,5,.55);bays(M(46,4)[0],M(0,4)[1],11,5,.5);q=Point(*M(40,-8)).buffer(20);P(q.difference(q.buffer(-11)),(150,146,140),1,(30,30,30));bays(M(42,17)[0],M(0,17)[1],12,4)
wash=R(*M(-9,-6),42,122,3);special.append(wash.buffer(16));pave(wash.buffer(18));B(wash,(64,150,158),7);P(affinity.scale(wash,.42,1.04),(58,60,66))
for k in range(5): P(R(M(-9,0)[0]+k*-1.2+2,M(0,-6)[1]-44+k*22,20,4,3),(228,92,70) if k%2 else (240,238,230))
# drag strip
ds=box(-2352,1828,-2166,2578).intersection(free);special.append(ds);P(box(-2322,1828,-2268,2594).difference(exist),(46,46,52));P(box(-2296,1838,-2293.5,2590),(230,226,210))
for z in (2478,1978):
    for i in range(10):
        for j in range(2): P(box(-2322+i*5.4,z+j*5,-2316.6+i*5.4,z+5+j*5),(240,240,236) if (i+j)%2 else (30,30,30))
pave(Polygon([(-2262,2130),(-2180,2120),(-2176,2500),(-2262,2512)]))
for k,(h,co) in enumerate([(48,0),(62,1),(44,0),(70,1),(52,0)]): B(R(-2240,2168+k*68,28,h,0),[(150,146,138),(126,66,60)][co],6,1)
for k in range(22): 
    if random.random()<.75: car(-2196+random.uniform(-3,3),2140+k*16,90+random.uniform(-8,8))
# south: meet lot of irregular shape, bowling hall, towers, used cars
lot=Polygon([M(34,346),(-1560,2690),(-1420,2676),(-1346,2680),(-1346,2950),(-1410,3040),(-1560,3056),M(34,440)]).intersection(free);special.append(lot);P(lot,(72,74,80))
bowl=Polygon([(-1690,2935),(-1560,2925),(-1552,3020),(-1600,3024),(-1602,3044),(-1688,3052)]);B(bowl,(140,66,62),10)
for z,n,a,x in((2712,15,1,-1570),(2756,15,1,-1575),(2800,16,-1,-1575),(2846,16,-1,-1580),(2892,15,-2,-1540),(2938,12,-3,-1530),(2984,9,-3,-1530)): bays(x,z,n,a,.72)
for k in range(5): P(R(-1650+k*3,2740+k*24,20,11,random.uniform(-14,14)),CAR[(k*2)%9],1,(20,20,20))
B(R(-1690,2712,44,30,3),(202,96,52),4);B(R(-1690,2870,34,34,2),(74,100,156),12);B(R(-1650,2872,34,34,2),(150,74,54),12)
for k in range(2): P(R(-1690+k*40,2870+k*2,10,24,2),(255,214,130))
isl=blob(-1392,2760,13,40);
used=Polygon([M(-84,378),M(-58,376),M(-56,418),M(-84,420)]).intersection(free);special.append(used);pave(used);[bays(M(-82,0)[0],M(0,z)[1],8,2,.95) for z in(383,391,399)];B(R(*M(-70,411),52,30,3),(200,152,74),5,1)
for k in range(0): P(Point(M(-83+k*3,0)[0],M(0,378.5)[1]).buffer(2.6),CAR[k])
gar=Polygon([M(-24,408),M(16,406),M(14,455),M(-24,458)]).intersection(free);special.append(gar);P(gar,(122,156,90))
walk([M(-24,430),M(-8,424),M(4,438),M(15,436)]);P(blob(*M(-6,444),18,13),(206,182,134))
SP=unary_union(special).buffer(4)
# real building outlines
bs=[tuple(map(float,t.split(','))) for t in open('/home/claude/nishi/osm_nishi.txt').read().split()]
n=0;have=[];KEEP=[]
WK=[(150,84,64),(76,112,118),(186,146,78),(104,108,116),(128,72,66),(92,116,92),(158,152,142)];HM=[(96,104,114),(120,92,80),(150,140,124),(84,90,100),(134,112,96),(172,160,142)]
for x,z,w,d,a in bs:
    X,Z=M(x,z);danchi=w>=38 and 145<z<232
    q=R(X,Z,max(w,5)*3.4,max(d,5)*3.4,a)
    if w*d<22: continue
    if q.intersects(SP) or (X<-2352): continue
    f=q.intersection(free)
    if f.is_empty or f.area<q.area*.5: continue
    if f.geom_type!='Polygon': f=max(f.geoms,key=lambda t:t.area)
    if any(f.intersection(o).area>.12*f.area for o in have): continue
    for o in have: f=f.difference(o.buffer(1.5))
    if f.is_empty or f.geom_type!='Polygon': continue
    have.append(f);n+=1;KEEP.append((f,danchi,x,z))
for p in [q for q,_ in S2[:3]]+LN+[gl['alley_n1']]: # fill gaps along the lanes, irregular, never everywhere
    ln=LineString(p);t=random.uniform(10,30)
    while t<ln.length:
        a,b_=ln.interpolate(t),ln.interpolate(min(t+2,ln.length))
        ang=math.degrees(math.atan2(b_.y-a.y,b_.x-a.x+1e-6))
        for sd in(-1,1):
            if random.random()<.72:
                w,d=random.uniform(20,36),random.uniform(24,38);o=sd*(d/2+random.uniform(20,30));nx,nz=-math.sin(math.radians(ang)),math.cos(math.radians(ang))
                q=R(a.x+nx*o,a.y+nz*o,w,d,ang+random.uniform(-5,5))
                if a.x>-2128 and free.contains(q.buffer(2)) and not q.intersects(SP) and all(q.distance(o_)>4 for o_ in have): have.append(q);KEEP.append((q,False,30 if a.y>1800 else 0,200 if a.y>1800 else 0));n+=1
        t+=random.uniform(30,52)
yd=unary_union([k[0].buffer(9,join_style=2) for k in KEEP if not k[1]]).buffer(9).buffer(-9).difference(unary_union(special)).intersection(free);P(yd,(142,138,124),.8)
for f,danchi,x,z in KEEP:
    if danchi: B(f,(206,196,176),12);[P(Point(*(np.array(f.centroid.coords[0])+[u,0])).buffer(3.5),(170,166,158)) for u in(-50,0,50)]
    elif z<135 and x<20 or x<-90: B(f,random.choice(WK),7,1)
    else: B(f,random.choice(HM),5,1)
print('buildings',n)
# other districts
for b in json.load(open(D+'tekko.json'))['items']:
    if X0<b[2]<X1 and Z0<b[3]<Z1:
        if b[1]=='Tree': trees.append((b[2],b[3],8,0))
        elif b[1] in('Turbine','Workshop'): B(R(b[2],b[3],150 if b[1]=='Turbine' else 100,50,-b[4]),(128,84,66),9,1)
        elif b[1]!='Mast': P(Point(b[2],b[3]).buffer(14),(128,120,112),1,(40,40,40))
for b in json.load(open(D+'ginmon.json'))['buildings']:
    if b[1]<X1: P(R(b[1],b[2],34,34),(212,200,172),.95,(120,110,90))
solid=unary_union([roads,RW.buffer(3),pond,pf]+BL+[box(-2326,1828,-2264,2594),lot.difference(isl),mall,used])
shr=R(*M(70,184),44,38);solid=solid.union(shr).union(R(*M(54,192.5),16,28))
# trees: thick in the park and grove, along the river, courtyards, back gardens, here and there on the streets
for _ in range(150): p=M(random.uniform(-86,5),random.uniform(248,331)); Point(p).within(park) and random.random()<.75 and tree(*p,random.uniform(7,14))
for _ in range(60): p=M(random.uniform(48,86),random.uniform(170,199)); Point(p).within(sh) and tree(*p,random.uniform(8,14),1)
for p in riv[::4]:
    for s in(-1,1): random.random()<.7 and tree(p[0]+random.uniform(-6,6),p[1]+s*random.uniform(24,30),random.uniform(6,10),2)
for _ in range(70): p=M(random.uniform(-86,-33),random.uniform(140,236)); tree(*p,random.uniform(5,10))
for _ in range(45): p=M(random.uniform(-24,15),random.uniform(406,457)); Point(p).within(gar) and tree(*p)
for _ in range(330): tree(random.uniform(-2345,-1530),random.uniform(1165,3110),random.uniform(4,8))
for _ in range(26): tree(-2356+random.uniform(-8,6),random.uniform(1160,2570),random.uniform(8,13),1)
for a,b_ in((-2166,1),(-2094,1)):
    z=1190
    while z<3100: random.random()<.6 and tree(a+random.uniform(-3,3),z,random.uniform(5,8));z+=random.uniform(26,70)
for _ in range(7): p=(random.uniform(-1402,-1382),random.uniform(2725,2795));trees.append((*p,8,0))
for z in(2700,2880,3010):
    for x in(-1560,-1450,-1360): P(R(x,z,6,6),(255,214,130),1,(60,50,30))
T3=[((52,98,50),(88,138,70)),((38,82,48),(64,112,62)),((86,124,58),(134,166,84))]
for x,z,r,k in trees: P(Point(x+3,z+4).buffer(r),(14,18,14),.3)
for x,z,r,k in trees:
    a,b_=T3[k];P(blob(x,z,r,r,.12,8),a);P(blob(x-r*.2,z-r*.25,r*.6,r*.6,.15,7),b_)
for _ in range(60): # cars parked in the lanes and yards
    x,z=random.uniform(-2100,-1540),random.uniform(1200,3100);q=R(x,z,8,17)
    if not q.intersects(solid) and not q.intersects(unary_union([park,gar,sh])): car(x,z,random.choice([0,90])+random.uniform(-6,6))
print('trees',len(trees),'parks',round((park.area+sh.area+gar.area)/ (565*1950)*100),'% of the area')
IT=[('Small workshops','real mix of tuning garages, tyre shops','and paint shops, no two rows alike',M(-120,60)),('Car wash','cars drive through it','',M(-9,-6)),('Parts mall','round ramp to parking on the roof','',M(63,-1)),('Shop lanes','crooked lanes, just wide enough','for one car, noodle stand, corner shops',M(-34,84)),('Apartment blocks','green courtyards, old balconies','',M(-57,190)),('Shrine in the trees','quiet grove behind a red gate','',M(81,196)),('River','winds through the district, trees and','a road along it, three bridges',(M(-45,236)[0],RL.interpolate(RL.project(Point(M(-45,236)))).y)),('River park','pond with island, football pitch,','playground, paths under big trees',M(-38,306)),('Drag strip','start lights, 140 m, pit garages','',(-2295,2330)),('Homes and gardens','small houses, vegetable plots','',M(52,222)),('Night meet car park','irregular lot with food trucks,','about 90 bays, floodlights',(-1480,2822)),('Bowling hall, parking towers','','',(-1625,2985)),('Used car lot','','',M(-70,392)),('Pocket park','','',M(-3,434))]
def tx(s,x,y,sz,b=0,col=(1,1,1)): g.new_path();g.select_font_face('DejaVu Sans',0,b);g.set_font_size(sz);g.set_source_rgb(*col);g.move_to(x,y);g.show_text(s);g.new_path()
def num(n,X,Y,r): 
    g.new_path();g.arc(X,Y,r,0,7);g.set_source_rgb(.96,.42,.18);g.fill_preserve();g.set_source_rgb(1,1,1);g.set_line_width(2.2);g.stroke();g.select_font_face('DejaVu Sans',0,1);g.set_font_size(r*1.05);e=g.text_extents(str(n));tx(str(n),X-e[2]/2-e[0],Y+r*.38,r*1.05,1)
for k,(a,b_,d_,(x,z)) in enumerate(IT,1): num(k,(x-X0)*S,(z-Z0)*S,17)
for s,x,z in(('Ginmon',-1412,2240),('Farmland',-2490,1500),('Tekko Yard',-2510,2790)):
    X,Y=(x-X0)*S,(z-Z0)*S;g.select_font_face('DejaVu Sans',0,1);g.set_font_size(19);e=g.text_extents(s);g.rectangle(X-e[2]/2-8,Y-19,e[2]+16,28);g.set_source_rgba(.05,.06,.1,.8);g.fill();tx(s,X-e[2]/2,Y+2,19,1)
px=(X1-X0)*S;g.rectangle(px,0,PW,H);g.set_source_rgb(.1,.11,.14);g.fill();G=(.8,.8,.84)
tx('Nishi',px+34,74,46,1);tx('Second plan, after a real Tokyo neighbourhood',px+34,108,19,0,G);y=160
for k,(a,b_,d_,_) in enumerate(IT,1):
    num(k,px+52,y+2,17);tx(a,px+86,y+9,22,1)
    for j,t in enumerate([t for t in(b_,d_) if t]): tx(t,px+86,y+36+j*24,17.5,0,G)
    y+=52+24*sum(1 for t in(b_,d_) if t)
y+=6
for col,t in(((52,54,60),'street that exists already'),((84,78,76),'new street'),((112,106,100),'narrow lane, one car wide')):
    g.rectangle(px+34,y,40,17);g.set_source_rgb(*[v/255 for v in col]);g.fill_preserve();g.set_source_rgb(*G);g.set_line_width(1);g.stroke();tx(t,px+86,y+15,17.5);y+=32
tx('Street and building shapes: © OpenStreetMap contributors (ODbL)',px+34,H-24,14.5,0,(.62,.62,.68))
su.write_to_png('/tmp/n2.png')
import cv2;cv2.imwrite('/home/claude/nishi/Nishi_plan.jpg',cv2.imread('/tmp/n2.png'),[1,88])

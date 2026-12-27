import json,math,random
import cairocffi as c
from shapely.geometry import *
from shapely.ops import unary_union
from shapely import affinity
random.seed(3)
D='/home/claude/car-game/Assets/City/Map/Data/'
X0,X1,Z0,Z1=-2620,-1330,980,3200;S=.8;PW=560
W,H=int((X1-X0)*S)+PW,int((Z1-Z0)*S)
su=c.ImageSurface(c.FORMAT_RGB24,W,H);g=c.Context(su)
def P(q,col,al=1,line=None,lw=1):
    for p in getattr(q,'geoms',[q]):
        if p.geom_type!='Polygon' or p.is_empty: continue
        for rg in [p.exterior]+list(p.interiors):
            for i,(x,z) in enumerate(rg.coords): (g.line_to if i else g.move_to)((x-X0)*S,(z-Z0)*S)
            g.close_path()
        g.set_source_rgba(*[v/255 for v in col],al)
        if line: g.fill_preserve();g.set_source_rgb(*[v/255 for v in line]);g.set_line_width(lw);g.stroke()
        else: g.fill()
def L(pts,w): return LineString(pts).buffer(w/2,cap_style=2,join_style=1)
def R(x,z,w,d,a=0): return affinity.rotate(box(x-w/2,z-d/2,x+w/2,z+d/2),a)
P(box(-9999,0,9999,9999),(108,130,80));P(box(-9999,0,-2345,2470),(122,108,66))
for k in range(20): P(box(-2620,1190+k*64,-2370,1194+k*64),(108,94,56))
rd=[];
for r in json.load(open(D+'roads.json'))['roads']:
    if r['id']=='ginmon_ug' or r['id']=='alley_n1' and 0: continue
    p=[(a[0],a[-1]) for a in r['points']];q=L(p,r['width'])
    if q.intersects(box(X0,Z0,X1,Z1)): rd.append((q,p,r['width']))
new=[([(-2132,1789),(-2000,1796),(-1850,1772),(-1690,1768),(-1511,1751)],44),([(-2122,2190),(-1960,2204),(-1800,2186),(-1640,2160),(-1497,2164)],44),([(-1850,2600),(-1842,2780),(-1856,2940),(-1850,3110)],36)]
road=unary_union([q for q,_,_ in rd]);nr=unary_union([L(p,w) for p,w in new])
P(unary_union([road.buffer(14),nr.buffer(9)]),(164,160,152));P(road,(50,52,58));P(nr,(78,70,66))
g.set_dash([10,12]);g.set_line_width(1.3)
for p,_ in [(p,0) for _,p,w in rd if w>30]+new:
    for i,(x,z) in enumerate(p): (g.line_to if i else g.move_to)((x-X0)*S,(z-Z0)*S)
    g.set_source_rgba(1,1,1,.5);g.stroke()
g.set_dash([])
busy=unary_union([road,nr]).buffer(9)
def yard(q,col=(112,108,102)): P(q.difference(busy),col)
def B(x,z,w,d,col,a=0,roof=None):
    q=R(x,z,w,d,a);P(affinity.translate(q,5,6),(15,15,20),.4);P(q,col,1,(30,28,30));
    if roof=='ridge': P(R(x,z,w,1.4,a) if w>d else R(x,z,1.4,d,a),(30,28,30),.6)
    if roof=='box':
        for k in range(2): P(R(x+(k-.5)*w*.4,z+random.uniform(-.2,.2)*d,9,7,a),(190,186,178))
    return q
CAR=[(206,60,50),(60,110,180),(230,190,70),(220,220,216),(40,40,46),(80,150,110),(230,120,50),(140,80,160)]
def cars(x0,z0,x1,z1,dx,dz,a,fill=.7,mark=True):
    z=z0
    while z<=z1:
        x=x0
        while x<=x1:
            if mark: P(R(x,z,10,19,a),(92,90,90),1,(210,208,200),.7)
            if random.random()<fill:
                q=R(x,z,7,15.5,a);P(q,random.choice(CAR),1,(20,20,20),.6);P(R(x,z,5.4,6,a),(30,34,42))
            x+=dx
        z+=dz
def tree(x,z):
    if not Point(x,z).buffer(8).intersects(busy): P(Point(x,z).buffer(8),(54,100,50));P(Point(x-2,z-2).buffer(4.5),(84,134,66))
SH=[(150,74,54),(64,104,112),(196,150,70),(92,96,104),(120,62,60),(84,112,86)]
def shops(pts):
    for i,(x,z,w,d) in enumerate(pts): B(x,z,w,d,SH[i%6],0,'ridge')
# west of the main street: tuning shops
yard(box(-2330,1160,-2160,1755));zz=1195;ws=[]
for d in(66,54,80,54,66,72,60): ws.append((-2215,zz+d/2,62,d-6));zz+=d+18
shops(ws);cars(-2290,1200,-2272,1740,24,24,90,.5)
# alley
yard(box(-2106,1175,-2025,1490))
for k in range(5): B(-2064,1310+k*38,46,30,SH[(k*2+1)%6],0,'box')
# car mall
yard(box(-1988,1240,-1545,1498));B(-1700,1365,230,120,(96,102,112),0)
cars(-1800,1335,-1600,1400,12,46,0,.55);P(affinity.translate(Point(-1840,1330).buffer(24),0,0).difference(Point(-1840,1330).buffer(11)),(150,146,140),1,(30,30,30))
WASH=B(-1935,1370,44,150,(60,150,160));P(R(-1935,1370,18,156),(60,60,66));[P(R(-1935,1310+k*24,24,4),(230,90,70) if k%2 else (240,240,236)) for k in range(6)]
cars(-1810,1470,-1590,1470,12,30,0,.6)
# first block: garages with dyno and paint, east part houses
yard(box(-2105,1590,-1545,1735));shops([(-2060,1665,60,70),(-1978,1660,70,60),(-1896,1662,56,64)])
B(-1790,1662,96,60,(196,150,70),0,'ridge');cars(-1720,1640,-1600,1700,12,50,0,.6)
# meet lot
yard(box(-2100,1825,-1540,2150),(70,72,78))
cars(-2050,1880,-1840,2110,12.5,46,0,.78);cars(-1730,1880,-1590,2110,12.5,46,0,.7)
ST=R(-1785,1980,60,40);P(ST,(196,92,52),1,(30,30,30))
for k in range(6): B(-1810+k*0,1868+k*0,0.1,0.1,(0,0,0)) if 0 else None
for k in range(5): B(-1785,2040+k*22,22,12,CAR[(k*3)%8])
for x in(-2075,-1825,-1745,-1565):
    for z in(1850,1990,2125): P(R(x,z,6,6),(255,214,130),1,(60,50,30))
B(-1785,1880,54,70,(176,70,52),0,'box')
# apartments
yard(box(-2100,2230,-1535,2575),(126,140,98))
for r in range(3):
    for k in range(3 if r!=1 else 4):
        x=-2010+k*(150 if r!=1 else 128);B(x+(18 if r==1 else 0),2290+r*105,108,30,(206,196,176) if (r+k)%2 else (190,170,150),random.uniform(-2,2),'box')
P(Point(-1610,2310).buffer(38),(196,176,130));P(R(-1612,2308,20,6,30),(220,80,60));P(R(-1600,2325,6,16),(70,120,190))
for _ in range(60): tree(random.uniform(-2085,-1550),random.choice([2262,2345,2370,2450,2475,2560])+random.uniform(-4,4))
cars(-1640,2420,-1560,2540,12,40,0,.6)
# drag strip
P(box(-2345,1830,-2170,2575),(112,108,102));P(box(-2312,1840,-2262,2590),(44,44,50))
P(box(-2288.5,1840,-2285.5,2590),(230,226,210))
for z in(2470,1970):
    for i in range(10):
        for j in range(2): P(box(-2312+i*5,z+j*5,-2307+i*5,z+5+j*5),(240,240,236) if (i+j)%2 else (30,30,30))
P(R(-2287,2482,10,5),(255,190,60),1,(30,30,30))
for k in range(6): B(-2238,2060+k*62,24,54,(150,146,140) if k%2 else (120,62,60))
cars(-2200,2040,-2200,2440,12,14,90,.7)
# south: used cars, parking towers, bowling
yard(box(-2095,2680,-1885,3130));cars(-2070,2720,-1910,2900,13,38,0,.92);B(-1990,2975,110,50,(196,150,70),0,'box')
for k in range(12): P(Point(-2080+k*16,2698).buffer(3),CAR[k%8])
cars(-2070,3060,-1910,3090,13,40,0,.6)
yard(box(-1815,2680,-1350,3060));
for k in range(4): B(-1770+k*44,2730,32,34,(70,96,150) if k%2 else (150,74,54));P(R(-1770+k*44,2730,10,26),(255,214,130))
B(-1690,2900,190,110,(120,62,60),0,'box');cars(-1560,2720,-1380,3000,12.5,44,0,.55)
for b in json.load(open(D+'tekko.json'))['items']:
    if X0<b[2]<X1 and Z0<b[3]<Z1:
        if b[1]=='Tree': P(Point(b[2],b[3]).buffer(7),(54,100,50))
        elif b[1] in('Turbine','Workshop'): B(b[2],b[3],150 if b[1]=='Turbine' else 100,50,(128,84,66),-b[4])
        elif b[1]!='Mast': P(Point(b[2],b[3]).buffer(14),(128,120,112),1,(40,40,40))
# Ginmon side
for b in json.load(open(D+'ginmon.json'))['buildings']: P(Point(b[1],b[2]).buffer(17,quad_segs=1),(214,200,170),.9,(120,110,90))
for t in range(1010,3190,46):
    for x in(-2166,-2098):
        tree(x,t+random.uniform(-6,6)) if random.random()<.45 else None
def T(t,x,z,n):
    X,Y=(x-X0)*S,(z-Z0)*S;g.new_path();g.arc(X,Y,19,0,7);g.set_source_rgb(.96,.44,.2);g.fill_preserve();g.set_source_rgb(1,1,1);g.set_line_width(2.5);g.stroke()
    g.select_font_face('DejaVu Sans',0,1);g.set_font_size(21);e=g.text_extents(str(n));g.move_to(X-e[2]/2-e[0],Y+8);g.show_text(str(n));g.new_path()
IT=[('Tuning street','workshops with open doors: engines,','tyres, paint, exhausts',-2215,1440),('Shop alley','tiny garages and a noodle stand,','just wide enough for one car',-2064,1400),('Drive-through car wash','cars really drive through it',"",-1935,1440),('Parts mall','big car parts store; a small round','ramp leads to parking on its roof',-1700,1365),('Performance garages','test bench and paint shop','for the expensive cars',-1978,1662),('Night meet car park','about 200 bays, stage, food trucks,','warm floodlights, small cafe',-1920,1990),('Drag strip','start lights, 140 m, room to brake,','pit garages beside it',-2287,2230),('Apartment blocks','old balconies, courtyards,','playground, trees',-1880,2395),('Used car lot','rows of cars, coloured flags','',-1990,2800),('Parking towers','narrow lit towers that hold cars','',-1705,2730),('Bowling and arcade hall','big roof sign without real names','',-1690,2900)]
for n,(a,b,d,x,z) in enumerate(IT,1): T(a,x,z,n)
px=(X1-X0)*S;g.rectangle(px,0,PW,H);g.set_source_rgb(.1,.11,.14);g.fill()
def tx(s,x,y,sz,b=0,col=(1,1,1)): g.select_font_face('DejaVu Sans',0,b);g.set_font_size(sz);g.set_source_rgb(*col);g.move_to(x,y);g.show_text(s)
tx('Nishi',px+34,74,46,1);tx('Car culture district, plan',px+34,110,22,0,(.8,.8,.84));y=172
for n,(a,b,d,_,_) in enumerate(IT,1):
    g.new_path();g.arc(px+52,y+2,18,0,7);g.set_source_rgb(.96,.44,.2);g.fill();g.select_font_face('DejaVu Sans',0,1);g.set_font_size(19);e=g.text_extents(str(n));g.set_source_rgb(1,1,1);g.move_to(px+52-e[2]/2-e[0],y+9);g.show_text(str(n))
    tx(a,px+86,y+9,23,1);tx(b,px+86,y+39,18.5,0,(.8,.8,.84));tx(d,px+86,y+64,18.5,0,(.8,.8,.84));y+=112 if d else 90
y+=14;g.rectangle(px+34,y,40,18);g.set_source_rgb(78/255,70/255,66/255);g.fill_preserve();g.set_source_rgb(.8,.8,.8);g.set_line_width(1);g.stroke();tx('new street (3)',px+86,y+16,18.5);y+=40
g.rectangle(px+34,y,40,18);g.set_source_rgb(50/255,52/255,58/255);g.fill_preserve();g.set_source_rgb(.8,.8,.8);g.stroke();tx('street that exists already',px+86,y+16,18.5)
for s,x,z in(('Ginmon',-1412,2240),('Farmland',-2480,1500),('Tekko Yard',-2510,2790)):
    X,Y=(x-X0)*S,(z-Z0)*S;g.select_font_face('DejaVu Sans',0,1);g.set_font_size(19);e=g.text_extents(s);g.rectangle(X-e[2]/2-8,Y-19,e[2]+16,28);g.set_source_rgba(.05,.06,.1,.8);g.fill();g.set_source_rgb(1,1,1);g.move_to(X-e[2]/2,Y+2);g.show_text(s)
su.write_to_png('/tmp/Nishi_plan.png')

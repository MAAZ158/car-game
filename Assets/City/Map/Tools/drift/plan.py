# Drift park between Kita and Nishi: plan in map coordinates; writes plan.pkl and Drift_park_plan.jpg
import sys,random,pickle;sys.path.insert(0,'/home/claude/kita')
from kbase import *
random.seed(12)
def spl(P,n=14,closed=False):
    P=[np.array(p,float) for p in P];Q=[P[-1]]+P+P[:2] if closed else [2*P[0]-P[1]]+P+[2*P[-1]-P[-2]];o=[]
    for i in range(1,len(Q)-2):
        a,b,c,d=Q[i-1:i+3]
        for t in np.linspace(0,1,n,endpoint=False): o.append(tuple(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)))
    o.append(tuple(Q[-2]) if not closed else o[0]);return o
rd={}
for r in R:
    if r['id'] in('drift_loop','drift_lane','drift_access','central_ave','market_st','nishi_1','kita_3','farm_lane_n','hanazono_rd','midtown_1','ginmon_x1'): rd[r['id']]=LineString([(p[0],p[-1]) for p in r['points']]).buffer(r['width']/2)
ROAD=unary_union(list(rd.values()));A=box(-2140,-90,-900,1190)
CIR=[(-1640,562),(-1760,527),(-1900,524),(-2020,562),(-2062,660),(-2000,748),(-1890,742),(-1800,682),(-1718,668),(-1668,732),(-1705,816),(-1805,850),(-1920,852),(-2020,890),(-2056,975),(-1992,1052),(-1880,1040),(-1790,985),(-1700,955),(-1622,895),(-1588,800),(-1590,670)]
cir=LineString(spl(CIR,closed=True));CW=46;circ=cir.buffer(CW/2)
hill=LineString(spl([(-1640,-30),(-1650,40),(-1720,85),(-1830,70),(-1930,80),(-2010,140),(-1985,215),(-1890,215),(-1800,165),(-1715,180),(-1690,250),(-1750,310),(-1860,300),(-1960,300),(-2010,350),(-1985,440)]));hillr=hill.buffer(15)
AVE=box(-1518,-60,-1478,412);PAD=Polygon([(-1395,505),(-1000,500),(-985,560),(-985,905),(-1010,930),(-1290,935),(-1395,900)])
PLAZA=Polygon([(-1548,470),(-1412,470),(-1412,790),(-1455,846),(-1530,846),(-1560,790),(-1560,470)]).difference(circ.buffer(6))
PADD=box(-1455,862,-1300,945);MEET=box(-1300,958,-985,1105);D05=box(-1452,958,-1318,1084)
POND=Polygon(spl([(-1330,120),(-1240,85),(-1130,110),(-1090,180),(-1130,250),(-1220,235),(-1290,265),(-1370,230),(-1385,165)],closed=True))
paths=[LineString(spl(p)) for p in([(-1478,150),(-1430,140),(-1400,90),(-1320,60),(-1200,45),(-1080,75),(-1040,170),(-1070,290),(-1200,300),(-1310,320),(-1410,280),(-1478,280)],[(-1310,320),(-1290,412)],[(-1080,75),(-1060,10)])]
coast=LineString(spl([(-1930,600),(-1800,590),(-1690,600),(-1625,650),(-1640,760),(-1740,760),(-1850,800),(-1960,810),(-2000,700)],closed=True))
WHEEL=(-1487,640);trees=[]
free=unary_union([box(-1210,440,-1170,506),box(-990,1010,-930,1050),box(-1165,930,-1125,962),ROAD.buffer(10),circ.buffer(20),hillr.buffer(5),AVE.buffer(3),PAD.buffer(12),PLAZA.buffer(3),PADD.buffer(4),MEET.buffer(6),D05.buffer(5),POND.buffer(4)]+[p.buffer(7) for p in paths]+[box(-1340,325,-1240,405),box(-1180,320,-1080,400)]);from shapely.prepared import prep;pf=prep(free);inA=prep(A)
def plant(n,b,ks,gap,s):
    m=0
    for _ in range(n*40):
        if m>=n: break
        x,z=random.uniform(b[0],b[2]),random.uniform(b[1],b[3])
        if pf.contains(Point(x,z)) or not inA.contains(Point(x,z)) or any(math.hypot(x-t[0],z-t[1])<gap for t in trees): continue
        trees.append((x,z,random.choice(ks),random.uniform(*s)));m+=1
for z in range(-20,405,36):
    for x in(-1529,-1467): trees.append((x,z,1,.75))
plant(150,(-2100,20,-1540,405),[2,2,2,4,1],15,(.6,1));plant(75,(-1460,20,-960,405),[1,3,3,4],20,(.6,.95));plant(70,(-2100,490,-1560,1110),[2,3,4],22,(.5,.8));plant(40,(-1560,480,-950,1125),[3,4,1],22,(.5,.8))
carou=(-1440,515);stand=[(-1412,560,-1398,760)]
PL=dict(CIR=cir,hill=hill,POND=POND,PAD=PAD,PLAZA=PLAZA,MEET=MEET,PADD=PADD,D05=D05,AVE=AVE,paths=paths,coast=coast,WHEEL=WHEEL,trees=trees,ROAD=ROAD)
pickle.dump(PL,open('plan.pkl','wb'));print('circuit',round(cir.length),'hill road',round(hill.length),'pad',round(PAD.area),'trees',len(trees),'closest legs ok',[round(min(cir.interpolate(a).distance(cir.interpolate(b)) for a in np.arange(0,cir.length,20) for b in np.arange(0,cir.length,20) if 160<abs(a-b)<cir.length-160))])
S=1.5;X_,Z_=-2170,-110;W_,H_=int(1300*S),int(1330*S);im=np.full((H_,W_,3),(118,160,134),np.uint8);P=lambda c:((np.array(c,float)[:,:2]-[X_,Z_])*S*16).astype(int)
def F(g,c,ol=None,t=1):
    for q in getattr(g,'geoms',[g]):
        if q.is_empty: continue
        cv2.fillPoly(im,[P(r.coords) for r in [q.exterior]+list(q.interiors)],c,cv2.LINE_AA,4)
        if ol: cv2.polylines(im,[P(r.coords) for r in [q.exterior]+list(q.interiors)],True,ol,t,cv2.LINE_AA,4)
def LN(l,c,t): cv2.polylines(im,[P(l.coords)],False,c,t,cv2.LINE_AA,4)
def dash(l,c,t,a,b):
    s=0
    while s<l.length: LN(LineString([l.interpolate(s),l.interpolate(min(s+a,l.length))]),c,t);s+=a+b
# forest and meadow tones
F(box(-2110,20,-1535,412),(98,140,112));F(ROAD.buffer(9),(178,186,190));F(ROAD,(84,80,76))
for k in rd:
    r=[r for r in R if r['id']==k][0];dash(LineString([(p[0],p[-1]) for p in r['points']]),(215,215,215),1,12,14)
F(PLAZA,(176,194,206));F(AVE,(176,194,206));F(AVE.buffer(-9),(150,170,184))
for p in paths: F(p.buffer(5),(168,190,204))
F(POND.buffer(3),(150,170,176));F(POND,(170,142,92))
F(hillr.buffer(1.5),(200,205,208));F(hillr,(92,88,84));dash(hill,(90,200,240),1,10,10)
F(circ.buffer(9),(120,170,160));F(circ.buffer(2),(225,225,230))
for sd in(1,-1): # red and white kerbs
    k=cir.parallel_offset(CW/2+1,'left' if sd>0 else 'right');k=max(getattr(k,'geoms',[k]),key=lambda q:q.length);dash(k,(60,60,205),4,9,9)
F(circ,(74,70,68))
F(PAD,(80,76,74),(225,225,230),3)
for x,z,r in((-1290,640,62),(-1290,790,62),(-1110,640,48),(-1110,790,48)): cv2.circle(im,tuple(P([(x,z)])[0]),int(r*S*16),(70,190,245),3,cv2.LINE_AA,4);cv2.circle(im,tuple(P([(x,z)])[0]),int(7*S*16),(60,60,210),-1,cv2.LINE_AA,4)
WAYS=[box(-1572,694,-1550,726),box(-1416,774,-1392,804),box(-1205,440,-1175,506),box(-990,1016,-930,1044),box(-1160,930,-1130,962),box(-1484,893,-1452,921),box(-1302,968,-1296,1000)]
for q in WAYS: F(q,(80,76,74))
rng=random.Random(3)
for _ in range(34): # tyre marks
    c=rng.choice([(-1290,640,62),(-1290,790,62),(-1110,640,48),(-1110,790,48)]);r=c[2]+rng.uniform(4,22);a=rng.uniform(0,360);cv2.ellipse(im,tuple(P([c])[0]),(int(r*S*16),)*2,0,a,a+rng.uniform(50,150),(52,49,48),2,cv2.LINE_AA,4)
for _ in range(60):
    s=rng.uniform(0,cir.length-90);o=rng.uniform(-14,14);l=substring_=LineString([cir.interpolate(s+t) for t in range(0,80,8)]);l=l.parallel_offset(o,'left') if abs(o)>1 else l
    if l.geom_type=='LineString' and not l.is_empty: LN(l,(54,51,50),2)
def bays(b,horizontal,w=12.5,d=21):
    F(b,(98,94,92),(205,205,210),2)
bays(MEET,1);bays(PADD,1);F(D05,(150,150,190),(90,90,140),2)
cl=[(200,120,60),(60,60,190),(220,220,225),(60,170,220),(70,60,60),(120,190,90)]
def car(x,z,a,c):
    F(affinity.translate(affinity.rotate(box(-3.4,-7.5,3.4,7.5),a),x,z),c,(40,40,40));F(affinity.translate(affinity.rotate(box(-2.7,-2.5,2.7,3.5),a),x,z),(70,60,50))
for z in(972,1012,1034,1090):
    for x in np.arange(-1290,-992,12.5):
        cv2.line(im,tuple(P([(x,z-10)])[0]),tuple(P([(x,z+10)])[0]),(205,205,210),1,cv2.LINE_AA,4)
        if rng.random()<.45: car(x+6.2,z,rng.uniform(-3,3),rng.choice(cl))
for i in range(6): F(box(-1450+25*i,868,-1428+25*i,884),cl[i],(50,50,50));car(-1439+25*i,902,rng.uniform(-8,8),rng.choice(cl))
for z,xs in((1058,(-1290,-1262,-1234,-1010)),(1068,())):
    for x in xs: F(box(x,z-6,x+20,z+6),rng.choice([(80,180,240),(90,90,220),(180,200,90)]),(50,50,50))
# coaster on its trestle
for t in np.arange(0,coast.length,11): a,b=coast.interpolate(t),coast.interpolate(t+1);n=np.array([-(b.y-a.y),b.x-a.x]);n=n/np.hypot(*n)*6;cv2.line(im,tuple(P([(a.x-n[0],a.y-n[1])])[0]),tuple(P([(a.x+n[0],a.y+n[1])])[0]),(150,196,226),3,cv2.LINE_AA,4)
for o in(3.2,-3.2): q=coast.parallel_offset(o,'left');[LN(g,(50,70,190),2) for g in getattr(q,'geoms',[q])]
# wheel, carousel, gates, stand, tower, booths
def sh(x,z,r): cv2.circle(im,tuple(P([(x+4,z+5)])[0]),int(r*S*16),(110,125,130),-1,cv2.LINE_AA,4)
F(box(-1560,633,-1414,647),(120,60,170),(70,30,110),2)
for i in range(11): x=-1556+i*14;F(Point(x,640).buffer(6),[(60,60,220),(60,190,245),(210,160,60),(120,190,90)][i%4],(50,50,50))
F(Point(*WHEEL).buffer(9),(230,230,235),(80,80,80),2)
sh(*carou,22);F(Point(*carou).buffer(21),(90,110,215),(60,60,130),2)
for i in range(8): a=i*math.pi/4;cv2.line(im,tuple(P([carou])[0]),tuple(P([(carou[0]+21*math.cos(a),carou[1]+21*math.sin(a))])[0]),(225,225,240),4,cv2.LINE_AA,4)
F(box(-1409,560,-1397,770),(150,130,90),(70,60,40),2)
for x in(-1407,-1404,-1401): LN(LineString([(x,561),(x,769)]),(200,190,170),1)
F(box(-1574,585,-1562,680),(150,130,90),(70,60,40),2);F(box(-1530,786,-1452,802),(200,150,110),(80,60,40),2);F(box(-1468,802,-1452,822),(230,200,170),(80,60,40),2)
F(box(-1525,414,-1471,424),(60,70,200),(30,30,110),2);F(box(-1522,832,-1468,842),(60,70,200),(30,30,110),2)
F(box(-1338,328,-1242,402),(150,200,214),(90,120,130),2);F(box(-1178,324,-1084,398),(120,180,160),(80,120,110),2)
for i in range(6): F(box(-1332+30*(i%3),334+36*(i//3),-1312+30*(i%3),348+36*(i//3)),cl[i],(60,60,60))
for x,z in((-1240,150),(-1200,185),(-1290,190),(-1160,170)): F(affinity.rotate(Point(x,z).buffer(5),0),(245,245,248),(120,120,120))
for x,z in((-1545,500),(-1540,560),(-1428,590),(-1432,700),(-1545,740),(-1520,760)): F(box(x,z,x+13,z+9),rng.choice([(70,170,240),(90,90,220),(200,170,80)]),(60,60,60))
F(box(-1530,-52,-1466,-44),(60,70,200),(30,30,110),2)
FL=[(-1395,500),(-1200,495),(-985,500),(-980,710),(-985,935),(-1200,945),(-1395,935),(-1580,505),(-1800,560),(-1960,640),(-1760,770),(-1880,800),(-1960,930),(-1840,930),(-1700,900),(-1940,1010)]
for x,z in FL: cv2.circle(im,tuple(P([(x,z)])[0]),int(6*S*16),(120,235,255),-1,cv2.LINE_AA,4);cv2.circle(im,tuple(P([(x,z)])[0]),int(6*S*16),(60,60,60),1,cv2.LINE_AA,4)
for x,z,k,s in trees:
    r=10*s;sh(x,z,r);c={1:(70,96,214),2:(64,100,54),3:(82,150,96),4:(70,130,78)}[k];cv2.circle(im,tuple(P([(x,z)])[0]),int(r*S*16),c,-1,cv2.LINE_AA,4);cv2.circle(im,tuple(P([(x-2*s,z-3*s)])[0]),int(r*.55*S*16),tuple(min(255,int(v*1.22)) for v in c),-1,cv2.LINE_AA,4)
from PIL import Image,ImageDraw,ImageFont
import glob
fb=[f for f in glob.glob('/usr/share/fonts/truetype/**/*Bold.ttf',recursive=True) if 'DejaVuSans-Bold' in f or 'LiberationSans-Bold' in f][0]
leg=[(1,'Ferris wheel, still turning','the landmark, seen from far away',(-1487,692)),(2,'Drift circuit','wide bends, kerbs, tyre walls',(-1900,524)),(3,'Big drift pad','figure eights to practise',(-1200,715)),(4,'Old roller coaster','the circuit runs under it',(-1850,625)),(5,'Forest hill road','narrow bends through pine trees',(-1890,215)),(6,'Park avenue','straight from Kita to the wheel',(-1498,150)),(7,'Lake with swan boats','quiet corner with paths',(-1235,175)),(8,'Carousel and old stalls','in the middle of the park',(-1440,515)),(9,'Grandstands','one for the circuit, one for the pad',(-1403,665)),(10,'Pits and control tower','start lights, repair tents',(-1375,905)),(11,'Night meet car park','food trucks, about 90 bays',(-1140,1000)),(12,'Dealership','stands already',(-1385,1040)),(13,'Playground and flea market','old teacups to sit in',(-1240,365))]
LW=560;out=Image.new('RGB',(W_+LW,H_+110),(28,30,36));out.paste(Image.fromarray(im[:,:,::-1]),(0,110));d=ImageDraw.Draw(out);f=lambda s:ImageFont.truetype(fb,s);fr=lambda s:ImageFont.truetype(fb.replace('-Bold','').replace('LiberationSans','LiberationSans-Regular') if 'DejaVu' in fb else fb.replace('Bold','Regular'),s)
d.text((34,26),'THE OLD FUN PARK  ·  drift park between Kita and Nishi',font=f(44),fill=(245,240,230))
for n,t,u,(x,z) in leg:
    X,Y=(x-X_)*S,(z-Z_)*S+110;d.ellipse((X-24,Y-24,X+24,Y+24),fill=(250,248,240),outline=(30,30,36),width=4);d.text((X,Y),str(n),font=f(26),fill=(30,30,36),anchor='mm')
    y=150+(n-1)*124;d.ellipse((W_+28,y,W_+76,y+48),fill=(250,248,240));d.text((W_+52,y+24),str(n),font=f(24),fill=(30,30,36),anchor='mm');d.text((W_+92,y-3),t,font=f(26),fill=(245,240,230));d.text((W_+92,y+32),u,font=fr(21),fill=(176,180,190))
d.ellipse((W_+36,1790,W_+66,1820),fill=(255,235,120));d.text((W_+92,1790),'floodlight',font=fr(22),fill=(176,180,190))
for t,x,z in(('KITA',-1700,-90),('Drift Lane',-1290,427),('NISHI',-2010,1165),('Central Avenue',-1700,1195)): d.text(((x-X_)*S,(z-Z_)*S+110),t,font=f(24),fill=(255,255,255),stroke_width=3,stroke_fill=(40,40,40),anchor='mm')
out=out.resize((1900,int(out.height*1900/out.width)),Image.LANCZOS);out.save('Drift_park_plan.jpg',quality=88);print(out.size)

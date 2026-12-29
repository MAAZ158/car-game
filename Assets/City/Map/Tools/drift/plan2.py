# Drift park between Kita and Nishi: plan in map coordinates; writes plan.pkl and Drift_track_plan.jpg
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
START=Polygon([(-1566,690),(-1452,690),(-1452,846),(-1548,846),(-1566,820)]);NEXIT=LineString(spl([(-1800,535),(-1790,490),(-1782,440)])).buffer(16)
D05=box(-1452,958,-1318,1084);trees=[]
free=unary_union([ROAD.buffer(12),circ.buffer(20),START.buffer(5),NEXIT.buffer(5),D05.buffer(6)]);from shapely.prepared import prep;pf=prep(free);inA=prep(A)
def plant(n,b,ks,gap,s):
    m=0
    for _ in range(n*40):
        if m>=n: break
        x,z=random.uniform(b[0],b[2]),random.uniform(b[1],b[3])
        if pf.contains(Point(x,z)) or not inA.contains(Point(x,z)) or any(math.hypot(x-t[0],z-t[1])<gap for t in trees): continue
        trees.append((x,z,random.choice(ks),random.uniform(*s)));m+=1
rnd=random.Random(8);CL=[(rnd.uniform(-2080,-970),rnd.uniform(0,400)) for _ in range(15)]+[(rnd.uniform(-1380,-970),rnd.uniform(490,1110)) for _ in range(10)]
for c in CL: q=rnd.uniform(45,95);plant(rnd.randint(9,17),(c[0]-q,c[1]-q*.8,c[0]+q,c[1]+q*.8),rnd.choice([[2,2,4],[1,3,4],[3,4],[2,3]]),14,(.6,1))
plant(45,(-2090,490,-1570,1110),[2,3,4],22,(.5,.8));plant(25,(-1560,850,-1460,1125),[3,4,1],20,(.5,.8));plant(40,(-2090,0,-960,1120),[1,2,3,4],24,(.5,.8))
pickle.dump(dict(CIR=cir,START=START,NEXIT=NEXIT,D05=D05,trees=trees,ROAD=ROAD),open('plan2.pkl','wb'));print('circuit',round(cir.length),'trees',len(trees))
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
F(ROAD.buffer(9),(178,186,190));F(ROAD,(84,80,76))
for k in rd:
    r=[r for r in R if r['id']==k][0];dash(LineString([(p[0],p[-1]) for p in r['points']]),(215,215,215),1,12,14)
F(START.buffer(2),(205,205,210));F(NEXIT.buffer(1.5),(200,205,208))
F(circ.buffer(9),(120,170,160));F(circ.buffer(2),(225,225,230))
for sd in(1,-1): # red and white kerbs
    k=cir.parallel_offset(CW/2+1,'left' if sd>0 else 'right');k=max(getattr(k,'geoms',[k]),key=lambda q:q.length);dash(k,(60,60,205),4,9,9)
F(circ,(74,70,68))
F(START,(80,76,74));F(NEXIT,(80,76,74))
rng=random.Random(3)
for _ in range(95):
    s=rng.uniform(0,cir.length-90);o=rng.uniform(-14,14);l=substring_=LineString([cir.interpolate(s+t) for t in range(0,80,8)]);l=l.parallel_offset(o,'left') if abs(o)>1 else l
    if l.geom_type=='LineString' and not l.is_empty: LN(l,(54,51,50),2)
def bays(b,horizontal,w=12.5,d=21):
    F(b,(98,94,92),(205,205,210),2)
F(D05,(150,150,190),(90,90,140),2)
cl=[(200,120,60),(60,60,190),(220,220,225),(60,170,220),(70,60,60),(120,190,90)]
def car(x,z,a,c):
    F(affinity.translate(affinity.rotate(box(-3.4,-7.5,3.4,7.5),a),x,z),c,(40,40,40));F(affinity.translate(affinity.rotate(box(-2.7,-2.5,2.7,3.5),a),x,z),(70,60,50))
for x in np.arange(-1552,-1458,12.5):
    cv2.line(im,tuple(P([(x,694)])[0]),tuple(P([(x,714)])[0]),(205,205,210),1,cv2.LINE_AA,4)
    if x<-1465 and rng.random()<.6: car(x+6.2,704,0,rng.choice(cl))
def sh(x,z,r): cv2.circle(im,tuple(P([(x+4,z+5)])[0]),int(r*S*16),(110,125,130),-1,cv2.LINE_AA,4)
FL=[(-1580,505),(-1800,560),(-1960,640),(-1760,770),(-1880,800),(-1960,930),(-1840,930),(-1700,900),(-1940,1010),(-1445,700),(-1640,640)]
TW=[(-2100,560),(-2100,690),(-1640,740),(-2098,1000),(-1960,1092),(-1640,800)]
for t in(500,560,1010,1070,1180,1690,1750,1830,95,2330): # tyre walls outside the bends
    pass
for a0,a1,sd in((330,640,1),(960,1130,-1),(1420,1720,1)):
    k=cir.parallel_offset(36,'left' if sd>0 else 'right');k=max(getattr(k,'geoms',[k]),key=lambda q:q.length);f_=k.length/cir.length;f0,f1=(a0*f_,a1*f_) if True else (0,0)
    g_=LineString([k.interpolate(t) for t in np.arange(f0,f1,6)]) if not circ.buffer(8).intersects(LineString([k.interpolate(t) for t in np.arange(f0,f1,6)])) else None
    if g_ is not None: LN(g_,(40,40,44),6);dash(g_,(235,235,240),6,6,18)
for x,z in FL: cv2.circle(im,tuple(P([(x,z)])[0]),int(6*S*16),(120,235,255),-1,cv2.LINE_AA,4);cv2.circle(im,tuple(P([(x,z)])[0]),int(6*S*16),(60,60,60),1,cv2.LINE_AA,4)
for x,z,k,s in trees:
    r=10*s;sh(x,z,r);c={1:(70,96,214),2:(64,100,54),3:(82,150,96),4:(70,130,78)}[k];cv2.circle(im,tuple(P([(x,z)])[0]),int(r*S*16),c,-1,cv2.LINE_AA,4);cv2.circle(im,tuple(P([(x-2*s,z-3*s)])[0]),int(r*.55*S*16),tuple(min(255,int(v*1.22)) for v in c),-1,cv2.LINE_AA,4)
from PIL import Image,ImageDraw,ImageFont
import glob
fb=[f for f in glob.glob('/usr/share/fonts/truetype/**/*Bold.ttf',recursive=True) if 'DejaVuSans-Bold' in f or 'LiberationSans-Bold' in f][0]
leg=[(1,'Drift track','wide bends, about 2,400 studs a lap',(-1900,524)),(2,'Start area','start lights, a few parking spaces',(-1510,770)),(3,'Second way in and out','to Drift Lane, good for chases',(-1786,478)),(4,'Trees and meadow','open ground, free for later ideas',(-1500,210)),(5,'Dealership','stands already',(-1385,1020))]
LW=560;out=Image.new('RGB',(W_+LW,H_+110),(28,30,36));out.paste(Image.fromarray(im[:,:,::-1]),(0,110));d=ImageDraw.Draw(out);f=lambda s:ImageFont.truetype(fb,s);fr=lambda s:ImageFont.truetype(fb.replace('-Bold','').replace('LiberationSans','LiberationSans-Regular') if 'DejaVu' in fb else fb.replace('Bold','Regular'),s)
d.text((34,26),'DRIFT TRACK  ·  between Kita and Nishi',font=f(44),fill=(245,240,230))
for n,t,u,(x,z) in leg:
    X,Y=(x-X_)*S,(z-Z_)*S+110;d.ellipse((X-24,Y-24,X+24,Y+24),fill=(250,248,240),outline=(30,30,36),width=4);d.text((X,Y),str(n),font=f(26),fill=(30,30,36),anchor='mm')
    y=150+(n-1)*124;d.ellipse((W_+28,y,W_+76,y+48),fill=(250,248,240));d.text((W_+52,y+24),str(n),font=f(24),fill=(30,30,36),anchor='mm');d.text((W_+92,y-3),t,font=f(26),fill=(245,240,230));d.text((W_+92,y+32),u,font=fr(21),fill=(176,180,190))
d.ellipse((W_+36,800,W_+66,830),fill=(255,235,120));d.text((W_+92,800),'floodlight',font=fr(22),fill=(176,180,190))
for t,x,z in(('KITA',-1700,-90),('Drift Lane',-1290,427),('NISHI',-2010,1165),('Central Avenue',-1700,1195)): d.text(((x-X_)*S,(z-Z_)*S+110),t,font=f(24),fill=(255,255,255),stroke_width=3,stroke_fill=(40,40,40),anchor='mm')
out=out.resize((1900,int(out.height*1900/out.width)),Image.LANCZOS);out.save('Drift_track_plan.jpg',quality=88);print(out.size)

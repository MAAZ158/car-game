# Hanazono, the sakura round Lake Sakuya: plan. Grown like the Hanamori forest. Writes lake.pkl
import sys,random,pickle;sys.path.insert(0,'/home/claude/kita')
from kbase import *
from scipy.ndimage import distance_transform_edt as edt
from collections import Counter
random.seed(77);np.random.seed(77)
X0F,Z0F,X1F,Z1F=-4480,-3120,-1800,-770;G=8;nx,nz=(X1F-X0F)//G+1,(Z1F-Z0F)//G+1
cm=cv2.imread(D+'colormap.png').astype(int)
def wat(x,z): p=cm[min(max(int((z+4750)/4),0),2374),min(max(int((x+4750)/4),0),2374)];return p[0]>p[2]+30
W=np.array([[wat(X0F+i*G,Z0F+j*G) for i in range(nx)] for j in range(nz)]);DW=edt(~W)*G # distance to water
H=np.array([[gy(X0F+i*G,Z0F+j*G) for i in range(nx)] for j in range(nz)],float);gz_,gx_=np.gradient(H,G);SL=np.hypot(gx_,gz_)
at=lambda f,x,z:float(f[min(max(int((z-Z0F)/G),0),nz-1),min(max(int((x-X0F)/G),0),nx-1)])
def noise(sc,seed):
    r=np.random.RandomState(seed);n=cv2.GaussianBlur(r.randn(nz+120,nx+120),(0,0),sc/G/2.2)[60:60+nz,60:60+nx];return (n-n.mean())/n.std()
dens=.6*noise(420,1)+.6*noise(170,2)+.3*noise(70,3);age=noise(520,4)*.8+noise(170,5)*.5;hue=noise(600,6)*.8+noise(130,7)*.5;edge=noise(130,8);dark=noise(420,9)*.8+noise(150,10)*.4
AR=box(X0F-150,Z0F-150,X1F+150,Z1F+150)
rd=[(LineString([(p[0],p[-1]) for p in r['points']]),r['width'],r['id'],r['mode']) for r in R];rd=[q for q in rd if q[0].intersects(AR)]
L={i:l for l,w,i,m in rd}
CIRC=[(-2375.0,-1187.5,66,24,'lantern'),(-3997.9,-3071.7,62,22,'pine')]
ISL=(-2860,-2030,68)
road=unary_union([l.buffer(w/2) for l,w,i,m in rd]+[Point(c[0],c[1]).buffer(c[2]) for c in CIRC])
STREET=['lake_loop','lake_loop_2','lake_link','torii_lane','hz_w1','hz_w2','hz_w3','hz_s1','hanazono_rd'] # the clean look
def spl(P,n=12):
    P=[np.array(p,float) for p in P];Q=[2*P[0]-P[1]]+P+[2*P[-1]-P[-2]];o=[]
    for i in range(1,len(Q)-2):
        a,b,c,d=Q[i-1:i+3]
        for t in np.linspace(0,1,n,endpoint=False): o.append(tuple(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)))
    return o+[tuple(P[-1])]
# the shore path: follows the water, sometimes nearer, sometimes farther
cx,cz,ra,rb=-2672,-2262,552,357
def shore(a,o): return (cx+(ra+o)*math.cos(a),cz+(rb+o)*math.sin(a))
sp=[shore(a,30+7*math.sin(3*a+1)+5*math.sin(7*a)) for a in np.linspace(math.radians(-8),math.radians(212),44)]
paths=[LineString(spl(sp,4))]
S=paths[0]
def join(i,t,extra=()): # from the loop road down to the shore path
    p=L[i].interpolate(t,normalized=True);q=S.interpolate(S.project(p));v=np.array([q.x-p.x,q.y-p.y]);v/=np.hypot(*v);a=np.array([p.x,p.y])+v*27;m=(a+[q.x,q.y])/2+np.array([-v[1],v[0]])*18;return LineString(spl([tuple(a),tuple(m),(q.x,q.y)]))
CAR=(-2672,-1722,120,44) # small car park at the end of lake_link, inside the loop
paths+=[LineString(spl([(-2672,-1744),(-2690,-1800),(-2668,-1850),tuple(S.interpolate(S.project(Point(-2668,-1880))).coords[0])])),LineString(spl([(-2855,-1922),(-2858,-1900),tuple(S.interpolate(S.project(Point(-2865,-1880))).coords[0])])),
 LineString(spl([(-3440,-2110),(-3400,-2150),(-3330,-2170),tuple(S.interpolate(S.project(Point(-3260,-2170))).coords[0])])),
 LineString(spl([(-3575,-2100),(-3640,-2120),(-3700,-2080),(-3730,-2060)])),LineString(spl([(-3050,-1555),(-3040,-1480),(-2960,-1440),(-2860,-1450),(-2790,-1400),(-2720,-1400)]))]
PT=unary_union([p.buffer(5) for p in paths]);PG=(-3745,-2035) # pagoda on the slope west of the loop
glades=[(-2660,-1795,330,62),(-3290,-1420,90,60),(-3800,-2700,95,60),(-2230,-1420,85,60),(-3080,-990,120,55),PG+(66,58)]
glade=lambda x,z:min((((x-g[0])/g[2])**2+((z-g[1])/g[3])**2)*(1+.16*math.sin(5*math.atan2(z-g[1],x-g[0])+g[0])) for g in glades)
KEEP=unary_union([box(-3237,-1345,-3107,-1188).buffer(14),box(CAR[0]-CAR[2]/2,CAR[1]-CAR[3]/2,CAR[0]+CAR[2]/2,CAR[1]+CAR[3]/2).buffer(8),Point(PG).buffer(52),box(-2130,-1260,-1700,-600)])
pk,pp=prep(KEEP),prep(PT);LW=L['nagamichi'];SH=L['shrine_rd_2']
inside=lambda x,z:x>-4460+max(0,0) and Point(x,z).distance(LW)>0 and (x>LW.interpolate(LW.project(Point(x,z))).x) and z<-790 and z>-3110
def setb(x,z): return 6+max(0,5+7*at(edge,x,z))
def valid(x,z,e=0):
    if not inside(x,z): return False
    p=Point(x,z);isl=math.hypot(x-ISL[0],z-ISL[1])<ISL[2]-8
    return not isl and at(DW,x,z)>13 and road.distance(p)>setb(x,z)+e and not pk.contains(p) and not pp.contains(p) and at(SL,x,z)<.62
rdL=unary_union([l for l,w,i,m in rd])
def light(x,z):
    d=rdL.distance(Point(x,z));g=glade(x,z);return max(0,min(1,max(1-abs(d-42)/45,1.6-g*.8 if g<2 else 0,1-at(DW,x,z)/70,-at(dens,x,z)*.55)))
T=[];cell={}
def ok(x,z,r):
    i,j=int(x//40),int(z//40)
    return all(math.hypot(q[0]-x,q[1]-z)>=(q[2]+r)*(.86 if q[2]>r*1.5 else 1) for a in(-1,0,1) for b in(-1,0,1) for q in cell.get((i+a,j+b),()))
def add(x,z,s,r,k,sp_,le,ld): T.append([x,z,sp_,s,random.uniform(0,360),le,ld,k]);cell.setdefault((int(x//40),int(z//40)),[]).append((x,z,r))
# old trees along the lake road, bent over it; thinner on the water side so that the view opens
for i in('lake_loop','lake_loop_2','lake_link'):
    l=L[i];w=48
    for sg in(-1,1):
        t=random.uniform(10,30)
        while t<l.length-8:
            q=np.array(l.interpolate(t).coords[0]);d=np.array(l.interpolate(t+3).coords[0])-np.array(l.interpolate(t-3).coords[0]);d/=np.hypot(*d);n=np.array([-d[1],d[0]])*sg;p=q+n*(w/2+random.uniform(8,14))
            water=(np.dot(n,np.array([cx,cz])-q)>0) and i!='lake_link';gap=random.choice([random.uniform(26,36),random.uniform(30,42),random.uniform(40,60)])*(1.75 if water else 1)
            if road.distance(Point(p))>7 and not pk.contains(Point(p)) and not pp.contains(Point(p)) and at(DW,*p)>13 and ok(*p,14): add(*p,random.triangular(1.35,1.95,1.6),17,'avenue',random.choice([1,1,2,3,3]),random.uniform(5,11),math.atan2(-n[1],-n[0])+random.gauss(0,.4))
            t+=gap
# at the water: leaning far out
for a in np.arange(0,2*math.pi,.018):
    if random.random()<.36:
        x,z=shore(a,random.uniform(14,22))
        if at(DW,x,z)>9 and at(SL,x,z)<.75 and not pp.contains(Point(x,z)) and road.distance(Point(x,z))>12 and ok(x,z,13) and math.hypot(x+2857,z+1925)>32: add(x,z,random.uniform(.95,1.5),15,'shore',random.choice([1,3,3]),random.uniform(9,17),math.atan2(cz-z,cx-x)+random.gauss(0,.35))
print('avenue and shore',len(T))
def species(x,z,k):
    v=at(dark,x,z)+max(0,(-2760-z)/130)*(x>-3150)+(.9 if at(SL,x,z)>.33 else 0)
    if k in('veteran','mature') and v>1.5 and random.random()<.72: return 4
    if random.random()<.04: return 5
    return 1 if (k=='sapling' or random.random()<.45) else 2 if random.random()<.5 else 3
for k,(s0,s1),r,tries,want,rule in [('veteran',(1.15,1.45),21,26000,330,lambda x,z,l:at(age,x,z)>.3),('mature',(.9,1.18),16,90000,1550,lambda x,z,l:at(age,x,z)>-.9),('young',(.56,.86),11,80000,620,lambda x,z,l:random.random()<.25+.9*l or at(age,x,z)<-.5),('sapling',(.32,.52),6.5,50000,300,lambda x,z,l:random.random()<.04+l*l*.7)]:
    n=0
    for _ in range(tries):
        if n>=want: break
        x,z=random.uniform(X0F,X1F),random.uniform(Z0F,Z1F)
        if random.random()>1/(1+math.exp(-(at(dens,x,z)+.3)*5)) or not valid(x,z,5 if k=='veteran' else 0): continue
        g=glade(x,z)
        if g<1 and not (k=='veteran' and g>.12 and random.random()<.05): continue
        l=light(x,z)
        if not rule(x,z,l): continue
        s=random.uniform(s0,s1);rr=r*s/((s0+s1)/2)*random.uniform(.84,1.25)
        if not ok(x,z,rr): continue
        sp_=species(x,z,k);add(x,z,s,rr,k,sp_,min(11,random.gammavariate(1.6,1.6))*(.25 if sp_>3 else 1),random.uniform(0,6.28));n+=1
        if sp_<4 and k in('mature','young') and random.random()<.12:
            a=random.uniform(0,6.28);q=random.uniform(3.2,6)*s;xx,zz=x+q*math.cos(a),z+q*math.sin(a)
            if valid(xx,zz): T.append([xx,zz,random.choice([1,2,3]),s*random.uniform(.6,.9),random.uniform(0,360),random.uniform(5,12),a,'twin'])
    print(k,n)
tint=[(1 if h<-.55 else 3 if h>.8 else 2) for h in (at(hue,t[0],t[1])+random.gauss(0,.35) for t in T)]
stalls=[(-2850+i*17+random.uniform(-2,2),-1712+random.uniform(-1.5,1.5)) for i in range(6)]
mats=[]
for _ in range(400):
    x,z=random.uniform(-2960,-2380),random.uniform(-1865,-1745)
    if len(mats)<26 and .1<glade(x,z)<1.1 and not PT.buffer(5).contains(Point(x,z)) and not KEEP.contains(Point(x,z)) and all(math.hypot(x-m[0],z-m[1])>22 for m in mats) and all(math.hypot(x-t[0],z-t[1])>7 for t in T): mats.append((x,z,random.uniform(0,180)))
o=[1220*(1 if math.hypot(t[0]+2672,t[1]+1800)>260 else 3) for t in T if math.hypot(t[0]+2672,t[1]+1800)<800]
print('trees',len(T),Counter(t[2] for t in T),'within 800 of the lawn',len(o),'triangles',round(sum(o)/1e6,2),'mats',len(mats))
pickle.dump(dict(T=T,tint=tint,W=W,road=road,rd=rd,STREET=STREET,CIRC=CIRC,ISL=ISL,paths=paths,PG=PG,CAR=CAR,stalls=stalls,mats=mats,glades=glades,grid=(X0F,Z0F,G),H=H),open('lake.pkl','wb'))

# Hanazono, the sakura round Lake Sakuya: plan, on the noise-displaced ground of terrain.py. Grown like the Hanamori forest. Writes lake.pkl
import sys,random,pickle;sys.path.insert(0,'/home/claude/kita')
from kbase import *
from scipy.ndimage import distance_transform_edt as edt
from collections import Counter
from scipy.ndimage import gaussian_filter,gaussian_filter1d
random.seed(77);np.random.seed(77)
X0F,Z0F,X1F,Z1F=-4480,-3120,-1800,-770;G=8;nx,nz=(X1F-X0F)//G+1,(Z1F-Z0F)//G+1
cm=cv2.imread(D+'colormap.png').astype(int)
TR=pickle.load(open('terrain.pkl','rb'));TX,TZ,TG,TH,TS=TR['X0'],TR['Z0'],TR['G'],TR['H'],TR['s'];gy0=gy
def tin(A,x,z):
    u,v=(x-TX)/TG,(z-TZ)/TG;i,j=int(u),int(v)
    if not(0<=i<A.shape[1]-1 and 0<=j<A.shape[0]-1): return None
    a,b=u-i,v-j;return float((A[j,i]*(1-a)+A[j,i+1]*a)*(1-b)+(A[j+1,i]*(1-a)+A[j+1,i+1]*a)*b)
def gy(x,z): q=tin(TH,x,z);return gy0(x,z) if q is None else q
def wat(x,z):
    q=tin(TS,x,z)
    if q is not None: return q<0 or tin(TR['BR'],x,z)<1 or tin(TR['river'].astype(float),x,z)>.5
    p=cm[min(max(int((z+4750)/4),0),2374),min(max(int((x+4750)/4),0),2374)];return p[0]>p[2]+30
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
ISL=(-2862,-2040,74)
road=unary_union([l.buffer(w/2) for l,w,i,m in rd]+[Point(c[0],c[1]).buffer(c[2]) for c in CIRC])
STREET=['lake_loop','lake_loop_2','lake_link','torii_lane','hz_w1','hz_w2','hz_w3','hz_s1','hanazono_rd'] # the clean look
def spl(P,n=12):
    P=[np.array(p,float) for p in P];Q=[2*P[0]-P[1]]+P+[2*P[-1]-P[-2]];o=[]
    for i in range(1,len(Q)-2):
        a,b,c,d=Q[i-1:i+3]
        for t in np.linspace(0,1,n,endpoint=False): o.append(tuple(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)))
    return o+[tuple(P[-1])]
# lines round the water: contours of the distance to the shore
cx,cz=-2672,-2262
def contour(level,sm):
    A=gaussian_filter(np.where(TR['isl']<20,-60,TS),sm);A=np.where(TR['river'],-9,A);c=max(cv2.findContours((A<level).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=len)[:,0].astype(float)
    c=np.stack([gaussian_filter1d(c[:,k],sm+1,mode='wrap') for k in(0,1)],1)*TG+[TX,TZ];return c
c=contour(30,3);an=np.degrees(np.arctan2(c[:,1]-cz,c[:,0]-cx));o=c[(an>-12)|(an<-160)];an=np.degrees(np.arctan2(o[:,1]-cz,o[:,0]-cx));an=np.where(an<-100,an+360,an);keep=(an>-8)&(an<186)
k=int(np.argmax(np.hypot(*(np.roll(o,-1,0)-o).T)));o=np.roll(o,-k-1,0);keep=np.roll(keep,-k-1);o=o[keep]
paths=[LineString(o[::4])]
S=paths[0]
col=[(z,tin(TS,-2858,z),tin(TR['isl'],-2858,z)) for z in np.arange(-2040,-1800,2)];BA_=max(z for z,a,b in col if b<0);BZ=min(z for z,a,b in col if a>0 and b>12 and z>BA_);print('bridge from',BA_,'to',BZ)
def join(i,t,extra=()): # from the loop road down to the shore path
    p=L[i].interpolate(t,normalized=True);q=S.interpolate(S.project(p));v=np.array([q.x-p.x,q.y-p.y]);v/=np.hypot(*v);a=np.array([p.x,p.y])+v*27;m=(a+[q.x,q.y])/2+np.array([-v[1],v[0]])*18;return LineString(spl([tuple(a),tuple(m),(q.x,q.y)]))
CAR=(-2672,-1722,120,44) # small car park at the end of lake_link, inside the loop
paths+=[LineString(spl([(-2672,-1744),(-2690,-1800),(-2668,-1850),tuple(S.interpolate(S.project(Point(-2668,-1880))).coords[0])])),LineString(spl([(-2858,BZ+4),(-2858,BZ+12),tuple(S.interpolate(S.project(Point(-2862,BZ+22))).coords[0])])),
 LineString(spl([(-3440,-2110),(-3400,-2150),(-3330,-2170),tuple(S.interpolate(S.project(Point(-3260,-2170))).coords[0])])),
 LineString(spl([(-3575,-2100),(-3640,-2120),(-3700,-2080),(-3730,-2060)])),LineString(spl([(-3050,-1555),(-3040,-1480),(-2960,-1440),(-2860,-1450),(-2790,-1400),(-2720,-1400)]))]
PT=unary_union([p.buffer(5) for p in paths]);PG=(-3745,-2035) # pagoda on the slope west of the loop
glades=[(-2640,-1800,300,58),(-3290,-1420,90,60),(-3800,-2700,95,60),(-2230,-1420,85,60),(-3080,-990,120,55),PG+(66,58)]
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
            q=np.array(l.interpolate(t).coords[0]);d=np.array(l.interpolate(t+3).coords[0])-np.array(l.interpolate(t-3).coords[0]);d/=np.hypot(*d);n=np.array([-d[1],d[0]])*sg;p=q+n*(w/2+random.uniform(9,15))
            water=(np.dot(n,np.array([cx,cz])-q)>0) and i!='lake_link';gap=random.choice([random.uniform(26,36),random.uniform(30,42),random.uniform(40,60)])*(1.75 if water else 1)
            if road.distance(Point(p))>7 and not pk.contains(Point(p)) and not pp.contains(Point(p)) and at(DW,*p)>13 and ok(*p,14): add(*p,random.triangular(1.3,1.8,1.5),17,'avenue',random.choice([6,6,6,1,3]),random.uniform(2,6),math.atan2(-n[1],-n[0])+random.gauss(0,.4))
            t+=gap
# at the water: leaning far out over it, in loose groups with open shore between
c=contour(11,2);gr=noise(110,33)
k=0
while k<len(c)-6:
    x,z=c[k];n=c[(k+5)%len(c)]-c[k-5];n=np.array([-n[1],n[0]]);n/=np.hypot(*n)+1e-9;g=TS[min(max(int((z+n[1]*8-TZ)/TG),0),TS.shape[0]-1),min(max(int((x+n[0]*8-TX)/TG),0),TS.shape[1]-1)];n=-n if g>TS[int((z-TZ)/TG),int((x-TX)/TG)] else n
    if at(gr,x,z)>-.35 and tin(TS,x,z)>6 and at(SL,x,z)<.9 and not pp.contains(Point(x,z)) and not pk.contains(Point(x,z)) and road.distance(Point(x,z))>14 and ok(x,z,11) and math.hypot(x+2858,z-BZ)>26: add(x,z,random.uniform(.85,1.35),14,'shore',random.choice([7,7,6,3]),random.uniform(0,5),math.atan2(n[1],n[0])+random.gauss(0,.3));T[-1][4]=-math.degrees(T[-1][6])+random.gauss(0,14)
    k+=int(random.uniform(4,15))
print('avenue and shore',len(T))
def species(x,z,k):
    v=at(dark,x,z)+max(0,(-2760-z)/130)*(x>-3150)+(.9 if at(SL,x,z)>.33 else 0)
    if k in('veteran','mature') and v>1.5 and random.random()<.72: return 4
    if random.random()<.04: return 5
    return 1 if k=='sapling' else 6 if random.random()<.5 else random.choice([1,2,3])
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
            if valid(xx,zz): T.append([xx,zz,random.choice([1,2,6]),s*random.uniform(.6,.9),random.uniform(0,360),random.uniform(5,12),a,'twin'])
    print(k,n)
OLD=[(-2905,-2030,1.15,40),(-2300,-2330,.6,200),(-2640,-1812,1.25,10),(-3290,-1420,1.2,120)] # very old ones: island, islet, lawn, glade
for x,z,q,w in OLD: T[:]=[t for t in T if math.hypot(t[0]-x,t[1]-z)>24*q];T.append([x,z,8,q,w,0,0,'old'])
tint=[(1 if h<-.55 else 3 if h>.8 else 2) for h in (at(hue,t[0],t[1])+random.gauss(0,.35) for t in T)]
stalls=[(-2850+i*17+random.uniform(-2,2),-1712+random.uniform(-1.5,1.5)) for i in range(6)]
mats=[]
for _ in range(400):
    x,z=random.uniform(-2960,-2380),random.uniform(-1865,-1745)
    if len(mats)<26 and .1<glade(x,z)<1.1 and not PT.buffer(5).contains(Point(x,z)) and not KEEP.contains(Point(x,z)) and all(math.hypot(x-m[0],z-m[1])>22 for m in mats) and all(math.hypot(x-t[0],z-t[1])>7 for t in T): mats.append((x,z,random.uniform(0,180)))
# rocks, reeds, lilies: where the bank is steep, where the water is shallow and calm
c=contour(0,.8);SH=[];stp=lambda x,z:tin(TR['st'],x,z)
for q in c[::2]:
    x,z=q;v=stp(x,z) or .5;w=at(gr,x*1.0,z)
    if v>.55 and random.random()<.34: SH.append(('rock',random.choice([1,1,2,2,3]),x+random.gauss(0,3),z+random.gauss(0,3),random.uniform(.5,1.35)))
    elif v<=.6 and random.random()<.30+.2*w: SH.append(('reed',random.choice([1,1,2]),x+random.gauss(0,4),z+random.gauss(0,4),random.uniform(.8,1.5)))
for _ in range(5000):
    x,z=random.uniform(-3250,-2100),random.uniform(-2660,-1880);v=tin(TS,x,z)
    if v is not None and -46<v<-9 and at(noise.__call__(90,44) if 0 else gr,x+300,z)>.55 and sum(q[0]=='lily' for q in SH)<70 and all(math.hypot(q[2]-x,q[3]-z)>11 for q in SH if q[0]=='lily'): SH.append(('lily',1,x,z,random.uniform(.8,1.5)))
for a in TR['ISL']:
    for k in range(int(a[2]/4)): t=random.uniform(0,6.28);SH.append(('rock',random.choice([1,2,2,3]),a[0]+a[2]*1.02*math.cos(t),a[1]+a[2]*1.02*math.sin(t),random.uniform(.4,1)))
print('shore pieces',Counter(q[0] for q in SH))
o=[1400*(1 if math.hypot(t[0]+2672,t[1]+1800)>260 else 3) for t in T if math.hypot(t[0]+2672,t[1]+1800)<800]
print('trees',len(T),Counter(t[2] for t in T),'within 800 of the lawn',len(o),'triangles',round(sum(o)/1e6,2),'mats',len(mats))
pickle.dump(dict(T=T,tint=tint,W=W,road=road,rd=rd,STREET=STREET,CIRC=CIRC,ISL=ISL,paths=paths,PG=PG,CAR=CAR,stalls=stalls,mats=mats,glades=glades,SH=SH,bridge=(BA_,BZ),grid=(X0F,Z0F,G),H=H),open('lake.pkl','wb'))

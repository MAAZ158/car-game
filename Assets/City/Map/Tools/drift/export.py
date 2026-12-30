# Drift track: lap as rows of edge points, kerbs, tyre walls, marks, masts, grown trees -> Data/drift_track.json for BuildDriftTrack.luau. Heights are not in it: all lies on one tilted plane
import sys,pickle,json;sys.path.insert(0,'/home/claude/kita')
from kbase import *
from scipy.ndimage import gaussian_filter1d
rng=random.Random(21);np.random.seed(21);R1=lambda v:round(float(v),2)
P=pickle.load(open('plan2.pkl','rb'));c0=P['CIR'];W=46;ROAD=P['ROAD']
n=int(c0.length//2);p=np.array([c0.interpolate(i/n*c0.length).coords[0] for i in range(n)])
for _ in range(2): p=gaussian_filter1d(p,9,axis=0,mode='wrap')                 # steady bends instead of the wavy ones of the drawing
def lap(p): d=np.roll(p,-1,0)-np.roll(p,1,0);t=d/np.linalg.norm(d,axis=1)[:,None];an=np.unwrap(np.arctan2(t[:,1],t[:,0]));l=np.linalg.norm(np.roll(p,-1,0)-p,axis=1);k=np.gradient(np.r_[an[-3:]-round((an[-1]-an[0])/(2*np.pi))*2*np.pi,an,an[:3]+round((an[-1]-an[0])/(2*np.pi))*2*np.pi])[3:-3]/l;return t,gaussian_filter1d(k,4,mode='wrap'),np.r_[0,np.cumsum(l)][:-1],l.sum()
t,k,s,L=lap(p);nor=np.c_[-t[:,1],t[:,0]];cir=LineString(np.r_[p,p[:1]]);ring=cir.buffer(W/2)
print('lap',L,'tightest radius',1/np.abs(k).max())
at=lambda q:int(np.searchsorted(s,q%L)%n)
# rows: short in bends, long on straights
rows=[];q=0
while q<L-6: i=at(q);rows.append(i);q+=min(22,max(7,.13/max(abs(k[i]),1e-4)))
start=box(-1572,690,-1440,862);north=(-1788,451)
mouth=lambda x,z:start.buffer(2).contains(Point(x,z)) or (abs(x-north[0])<27 and z<520)
bend=np.abs(k)>1/210;RW=[]
for i in rows:
    a,b=p[i]+nor[i]*W/2,p[i]-nor[i]*W/2;RW.append([R1(a[0]),R1(a[1]),R1(b[0]),R1(b[1]),int(bend[i])*(1+int(mouth(*a)))*0+(2 if mouth(*a) else int(bend[i])),2 if mouth(*b) else int(bend[i])]) # side: 0 white line, 1 kerb, 2 open
# tyre walls outside the big bends, gravel in front of them
walls=[];gravel=[]
for s0,s1 in((335,660),(925,1120),(1425,1720)):
    m=(s0+s1)/2/c0.length*L;half=(s1-s0)/2;sg=-np.sign(k[at(m)])    # outside
    d=m-half;last=None;H=22
    while d<m+half:
        i=at(d);o=p[i]+nor[i]*sg*(W/2+13)
        if last is None or np.linalg.norm(o-last[0])>=8.6:
            if last is not None: mid=(o+last[0])/2;u=(o-last[0])/np.linalg.norm(o-last[0]);inw=-nor[i]*sg;walls.append([R1(mid[0]),R1(mid[1]),R1(inw[0]),R1(inw[1])])
            last=(o,)
        d+=.5
    gravel.append([[R1(v) for v in p[at(d)]+nor[at(d)]*sg*(W/2+7.5)] for d in np.arange(m-half+6,m+half-6,6)])
marks=[]
for d in np.arange(0,L-20,40):
    i=at(d);b=abs(k[i])>1/170;marks.append([R1(p[i][0]),R1(p[i][1]),R1(t[i][0]),R1(t[i][1]),(1 if k[i]>0 else -1) if b else 0])
masts=[(-1535,505),(-1800,566),(-1965,640),(-1752,768),(-1888,800),(-1965,935),(-1835,925),(-1698,893),(-1940,1003),(-1440,684),(-1640,628)]
masts=[(x,z) for x,z in masts if ring.distance(Point(x,z))>5 or print('mast on the track',x,z)]
mk=[]
for x,z in masts: q=cir.interpolate(cir.project(Point(x,z)));mk.append([x,z,R1((q.x-x)/math.hypot(q.x-x,q.y-z)),R1((q.y-z)/math.hypot(q.x-x,q.y-z))])
# trees: grown like the forests: a soil map, old ones first, young ones into the light that is left, near their own kind
A=box(-2105,-15,-955,1125);D05=box(-1462,948,-1308,1094);nx=box(north[0]-30,440,north[0]+30,530)
no=unary_union([ROAD.buffer(13),ring.buffer(24),start.buffer(12),D05,nx]);pn=prep(no);pa=prep(A)
f=lambda sc,sd:(lambda g:(g-g.min())/(g.max()-g.min()))(__import__('scipy.ndimage',fromlist=['x']).gaussian_filter(np.random.RandomState(sd).randn(300,300),sc))
soil,kind=f(17,3),f(26,5);g=lambda F_,x,z:float(F_[min(299,int((z+20)/4)),min(299,int((x+2110)/4))]);T=[]
for size,tries in((1.05,2600),(.8,3600),(.55,3000),(.38,1500)):
    for _ in range(tries):
        x,z=rng.uniform(-2105,-955),rng.uniform(-15,1125);w=g(soil,x,z);inner=-2090<x<-1570 and z>490
        if rng.random()>max(0,(w-(.72 if inner else .64))*4.2) or not pa.contains(Point(x,z)) or pn.contains(Point(x,z)): continue
        sz=size*rng.uniform(.85,1.18);
        if any(math.hypot(x-a[0],z-a[1])<11*(sz+a[3])*(.62 if size<.6 else .8) for a in T if abs(a[0]-x)<26): continue
        if any(math.hypot(x-a[0],z-a[1])<12 for a in masts): continue
        h=g(kind,x,z)+rng.gauss(0,.05);kd=1 if h<.38 else 2 if h<.47 else 3 if h<.62 else 1 if h<.72 else 4
        T.append([R1(x),R1(z),kd,round(sz,2),rng.randrange(360)])
bush=[]
for a in T:
    if a[3]>.7 and rng.random()<.4:
        an=rng.uniform(0,6.28);x,z=a[0]+rng.uniform(7,13)*math.cos(an),a[1]+rng.uniform(7,13)*math.sin(an)
        if not pn.contains(Point(x,z)): bush.append([R1(x),R1(z),rng.randrange(360),round(rng.uniform(.7,1.3),2)])
g0=at(np.argmin(np.hypot(p[:,0]+1587,p[:,1]-812))*L/n);line=[R1(v) for v in(*p[g0],*t[g0])]
D=dict(plane=[-.0098228,-.0063859,28.762,-1800,790],wide=W,rows=RW,walls=walls,gravel=gravel,marks=marks,masts=mk,line=line,start=[-1572,690,-1440,862],lane=[north[0],451,20],access=[-1488.3,839.2],trees=T,bush=bush)
s_=json.dumps(D,separators=(',',':'));open('/home/claude/car-game/Assets/City/Map/Data/drift_track.json','w').write(s_)
print(len(s_),'rows',len(RW),'walls',len(walls),'marks',len(marks),'trees',len(T),np.bincount([a[2] for a in T]),'bush',len(bush),'line',line)
pickle.dump(dict(D=D,ring=ring,ROAD=ROAD),open('exp.pkl','wb'))
S=1.25;im=np.full((int(1200*S),int(1210*S),3),(104,150,122),np.uint8);Q=lambda c:((np.array(c,float)-[-2130,-50])*S*16).astype(int)
for q in getattr(ROAD,'geoms',[ROAD]): cv2.fillPoly(im,[Q(r.coords) for r in[q.exterior]+list(q.interiors)],(92,86,82),cv2.LINE_AA,4)
for l in gravel: cv2.polylines(im,[Q(l)],False,(150,170,178),int(10*S),cv2.LINE_AA,4)
def quad(c,col): cv2.fillPoly(im,[Q(c)],col,cv2.LINE_AA,4)
quad([(-1572,690),(-1440,690),(-1440,862),(-1572,862)],(70,66,64));quad([(north[0]-20,451),(north[0]+20,451),(north[0]+20,520),(north[0]-20,520)],(70,66,64))
for a,b in zip(RW,RW[1:]+RW[:1]): quad([a[:2],b[:2],b[2:4],a[2:4]],(70,66,64))
for j,(a,b) in enumerate(zip(RW,RW[1:]+RW[:1])):
    for o,fl in((0,4),(2,5)):
        if a[fl]<2: cv2.polylines(im,[Q([a[o:o+2],b[o:o+2]])],False,((60,60,205) if j%2 else (235,235,235)) if a[fl]==1 else (235,235,235),3 if a[fl]==1 else 1,cv2.LINE_AA,4)
M=[cv2.imread('/home/claude/propswt/Assets/Props/Track_Marks/Export/Track_Skids_%s.png'%u,-1) for u in('Straight','Bend')]
for m in marks:
    im0=M[abs(m[4])];im0=im0[::-1,::-1] if m[4]<0 else im0;u=np.array(m[2:4]);v=np.array([-u[1],u[0]]);c=np.array(m[:2]);q=lambda a,b:(c+v*a+u*b-[-2130,-50])*S
    H=cv2.getPerspectiveTransform(np.float32([(0,0),(1024,0),(1024,1024),(0,1024)]),np.float32([q(-25,28),q(25,28),q(25,-28),q(-25,-28)]));w=cv2.warpPerspective(cv2.GaussianBlur(im0,(0,0),4),H,(im.shape[1],im.shape[0]));a=w[...,3:]/255.;im=(im*(1-a)+w[...,:3]*a).astype(np.uint8)
for w in walls: cv2.circle(im,tuple(Q([w[:2]])[0].tolist()),int(3.6*S*16),(50,50,190),-1,cv2.LINE_AA,4)
for m in mk: cv2.circle(im,tuple(Q([m[:2]])[0].tolist()),int(5*S*16),(120,235,255),-1,cv2.LINE_AA,4)
C={1:(72,130,84),2:(52,92,48),3:(48,96,216),4:(70,110,66)}
for a in sorted(T,key=lambda a:a[3]):
    r=11*a[3];x,y=Q([a[:2]])[0].tolist();cv2.circle(im,(x+50,y+60),int(r*S*16),(80,112,92),-1,cv2.LINE_AA,4);cv2.circle(im,(x,y),int(r*S*16),C[a[2]],-1,cv2.LINE_AA,4);cv2.circle(im,(x-20,y-30),int(r*.55*S*16),tuple(min(255,int(v*1.25)) for v in C[a[2]]),-1,cv2.LINE_AA,4)
quad([(-1452,958),(-1318,958),(-1318,1084),(-1452,1084)],(150,150,190));cv2.imwrite('Drift_track_build.jpg',im)

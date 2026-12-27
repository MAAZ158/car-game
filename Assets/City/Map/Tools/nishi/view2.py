import sys,math,subprocess,json,pickle,numpy as np,cv2
sys.path.insert(0,'/home/claude/mid')
from base import gy,D
from shapely.geometry import *
from shapely.prepared import prep
G=pickle.load(open('ng.pkl','rb'));DD=json.load(open(D+'nishi_ground.json'))
cam,tgt,fov,out=[np.array(eval('('+a+')'),float) for a in sys.argv[1:3]]+[float(sys.argv[3]),sys.argv[4]]
W,Hh=1500,900;f=tgt-cam;f/=np.linalg.norm(f);r=np.cross(f,[0,1,0]);r/=np.linalg.norm(r);u=np.cross(r,f);k=W/2/math.tan(math.radians(fov/2))
CV=(f,r,u,k)
hole=prep(G['RL'].buffer(20.5,cap_style=2).union(G['RP']));pw=prep(G['pond']);ex=prep(G['EX']);
TR=[];sun=np.array([.45,.8,.35]);sun/=np.linalg.norm(sun)
def tri(P,c,n=None):
    n=np.cross(P[1]-P[0],P[2]-P[0]);n=n/(np.linalg.norm(n)+1e-9);s=.55+.5*abs(n@sun);TR.append((P,np.clip(np.array(c)[::-1]*s,0,255)))
x0,x1,z0,z1=-2404,-1310,1120,3170;d=6
hg={}
def g_(x,z):
    if (x,z) not in hg: hg[(x,z)]=gy(x,z)
    return hg[(x,z)]
for x in range(x0,x1,d):
    for z in range(z0,z1,d):
        p=Point(x+d/2,z+d/2)
        if hole.contains(p) or pw.contains(p): continue
        e=ex.contains(p);o=.55 if e else 0;c=(66,68,74) if e else ((104,128,74) if (x//18+z//18)%2 else (108,133,77))
        q=[np.array([a,g_(a,b)+o,b]) for a,b in((x,z),(x+d,z),(x+d,z+d),(x,z+d))];tri([q[0],q[1],q[2]],c);tri([q[0],q[2],q[3]],c)
B_=json.load(open(D+'nishi_buildings.json'))
for l in list(open('/tmp/g.txt'))+list(open('/tmp/b.txt')):
    pass
    if not l.startswith('P\t'): continue
    a=l.rstrip().split('\t');v=list(map(float,a[3:]));c=np.array(v[:3]);X,Y,Z=[np.array(v[3+3*i:6+3*i]) for i in range(3)];s=v[12:15];col=v[15:18]
    if a[2] in('GoalNet',): continue
    C=[c+X*s[0]/2*i+Y*s[1]/2*j+Z*s[2]/2*k_ for i in(-1,1) for j in(-1,1) for k_ in(-1,1)]
    for q in((0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5)): tri([C[q[0]],C[q[1]],C[q[2]]],col);tri([C[q[0]],C[q[2]],C[q[3]]],col)
HT=dict(Garage=(45,35,24,(150,76,54)),Garage_B=(45,35,24,(70,112,112)),Factory=(60,30,29,(122,128,118)),House=(22,32,33,(206,196,176)),Danchi=(153,31.5,54,(204,198,182)),PartsMall=(135,75.6,20.7,(190,120,60)),TyreShop=(55,35,22,(214,176,60)),Bowling=(130,90,35,(150,66,58)),ParkingTower=(34,34,110,(110,130,150)),UsedCars=(52,30,20,(200,164,84)),Shop=(20,30,23,(120,92,70)),ModernHouse=(24,28,29,(190,190,188)),CornerStore=(28,28,22,(214,206,180)),Apartment=(46,32,33,(176,164,146)),OldHouse=(30,30,20,(110,96,88)),TempleHall=(50,42,39,(110,64,48)),CarWash=(42,120,25,(70,150,148)),Playground=(35,25,13,(200,80,60)),FoodTruck=(21,8,11,(220,90,60)))
for it in B_['items']:
    w,dd,h,c=HT[it[0]];a=math.radians(it[4]);X=np.array([math.cos(a),0,-math.sin(a)]);Z=np.array([math.sin(a),0,math.cos(a)]);o=np.array([it[1],it[3],it[2]]);e=h*(.72 if it[0] in('Garage','Garage_B','Factory','House','OldHouse','Shop','TempleHall','Bowling') else 1)
    if it[0]=='CarWash': o=o+np.array([0,.1,0])
    r_=random_=(hash((it[1],it[2]))%5-2)*7;c=tuple(max(0,v+r_) for v in c)
    b=[o+X*w/2*i+Z*dd/2*j for i,j in((-1,-1),(1,-1),(1,1),(-1,1))];up=np.array([0,e,0]);t_=[p+up for p in b]
    for i in range(4):
        j=(i+1)%4;tri([b[i],b[j],t_[j]],c);tri([b[i],t_[j],t_[i]],c)
    if e<h:
        k=np.array([0,h-e,0]);m1,m2=(t_[0]+t_[3])/2+k,(t_[1]+t_[2])/2+k;rc=(84,80,82)
        for q in([t_[0],t_[1],m2],[t_[0],m2,m1],[t_[3],t_[2],m2],[t_[3],m2,m1]): tri(q,rc)
        tri([t_[0],t_[3],m1],c);tri([t_[1],t_[2],m2],c)
    else: tri([t_[0],t_[1],t_[2]],(150,146,140));tri([t_[0],t_[2],t_[3]],(150,146,140))
    for f_ in range(max(1,int(h/12))): # windows on the front
        for u in np.arange(-w/2+5,w/2-3,9):
            p=o-Z*(dd/2+.15)+X*u+np.array([0,4+f_*11.,0])
            if 4+f_*11+5<e+1: q=[p,p+X*4.6,p+X*4.6+np.array([0,5.,0]),p+np.array([0,5.,0])];tri(q[:3],(255,214,140));tri([q[0],q[2],q[3]],(255,214,140))
for t in DD['trees']+B_['trees']:
    y=g_(t[0],t[1]);c={1:(70,112,56),2:(176,84,52),3:(96,136,62),4:(52,88,60)}[t[2]];R=12*t[3]
    for h0,h1,q in((0,14,1.2),(12,20,R*.8),(18,30,R),(28,38,R*.65)):
        col=(96,76,58) if q==1.2 else c
        ring=[(math.cos(a),math.sin(a)) for a in np.linspace(0,6.283,9)]
        for a,b in zip(ring,ring[1:]):
            A=np.array([t[0]+a[0]*q,y+h0*t[3],t[1]+a[1]*q]);B=np.array([t[0]+b[0]*q,y+h0*t[3],t[1]+b[1]*q]);up=np.array([0,(h1-h0)*t[3],0]);tri([A,B,B+up],col);tri([A,B+up,A+up],col);tri([A+up,B+up,np.array([t[0],y+h1*t[3]+2,t[1]])],col)
f,r,u,k=CV
P=np.array([t[0] for t in TR],float)-cam;C=np.array([t[1] for t in TR],float)
zc=P@f;xc=P@r;yc=P@u;zz=np.maximum(zc,.5);sx=W/2+k*xc/zz;sy=Hh/2-k*yc/zz
o=np.concatenate([np.stack([sx,sy,zc],2).reshape(-1,9),C],1).astype(np.float32)
im=subprocess.run(['./zb',str(W),str(Hh)],input=o.tobytes(),stdout=subprocess.PIPE).stdout;cv2.imwrite(out,np.frombuffer(im,np.uint8).reshape(Hh,W,3))

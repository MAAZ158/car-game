import sys,math,subprocess,json,pickle,numpy as np,cv2
sys.path.insert(0,'/home/claude/mid')
from base import gy,D
from shapely.geometry import *
from shapely.prepared import prep
G=pickle.load(open('ng.pkl','rb'));DD=json.load(open(D+'nishi_ground.json'))
cam,tgt,fov,out=[np.array(eval('('+a+')'),float) for a in sys.argv[1:3]]+[float(sys.argv[3]),sys.argv[4]]
W,Hh=1500,900;f=tgt-cam;f/=np.linalg.norm(f);r=np.cross(f,[0,1,0]);r/=np.linalg.norm(r);u=np.cross(r,f);k=W/2/math.tan(math.radians(fov/2))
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
for l in open('/home/claude/rb/t/tk.txt'):
    pass
    if not l.startswith('P\t'): continue
    a=l.rstrip().split('\t');v=list(map(float,a[3:]));c=np.array(v[:3]);X,Y,Z=[np.array(v[3+3*i:6+3*i]) for i in range(3)];s=v[12:15];col=v[15:18]
    if a[2] in('GoalNet',): continue
    C=[c+X*s[0]/2*i+Y*s[1]/2*j+Z*s[2]/2*k_ for i in(-1,1) for j in(-1,1) for k_ in(-1,1)]
    for q in((0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5)): tri([C[q[0]],C[q[1]],C[q[2]]],col);tri([C[q[0]],C[q[2]],C[q[3]]],col)
for t in DD['trees']:
    y=g_(t[0],t[1]);c={1:(70,112,56),2:(176,84,52),3:(96,136,62),4:(52,88,60)}[t[2]];R=12*t[3]
    for h0,h1,q in((0,14,1.2),(12,20,R*.8),(18,30,R),(28,38,R*.65)):
        col=(96,76,58) if q==1.2 else c
        ring=[(math.cos(a),math.sin(a)) for a in np.linspace(0,6.283,9)]
        for a,b in zip(ring,ring[1:]):
            A=np.array([t[0]+a[0]*q,y+h0*t[3],t[1]+a[1]*q]);B=np.array([t[0]+b[0]*q,y+h0*t[3],t[1]+b[1]*q]);up=np.array([0,(h1-h0)*t[3],0]);tri([A,B,B+up],col);tri([A,B+up,A+up],col);tri([A+up,B+up,np.array([t[0],y+h1*t[3]+2,t[1]])],col)
P=np.array([t[0] for t in TR],float)-cam;C=np.array([t[1] for t in TR],float)
zc=P@f;xc=P@r;yc=P@u;zz=np.maximum(zc,.5);sx=W/2+k*xc/zz;sy=Hh/2-k*yc/zz
o=np.concatenate([np.stack([sx,sy,zc],2).reshape(-1,9),C],1).astype(np.float32)
im=subprocess.run(['./zb',str(W),str(Hh)],input=o.tobytes(),stdout=subprocess.PIPE).stdout;cv2.imwrite(out,np.frombuffer(im,np.uint8).reshape(Hh,W,3))

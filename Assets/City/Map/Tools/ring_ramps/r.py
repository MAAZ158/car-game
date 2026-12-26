import sys;sys.path.insert(0,'/home/claude/rb')
import os;os.chdir('..')
from spi import *
import cairocffi as c
L=[l.rstrip('\n').split('\t') for l in open('t/o.txt') if l.startswith('P\t')]
F=[]
def boxf(p,x,y,z,s,col,al=1,only=None):
    p,x,y,z=map(np.array,(p,x,y,z));hx,hy,hz=x*s[0]/2,y*s[1]/2,z*s[2]/2
    for n,a,b,q in((hx,hy,hz,x),(-hx,hy,hz,-x),(hy,hx,hz,y),(-hy,hx,hz,-y),(hz,hx,hy,z),(-hz,hx,hy,-z)):
        ctr=p+n;F.append(([ctr+a+b,ctr+a-b,ctr-a-b,ctr-a+b],q,col,al))
def poly(pg,y0,y1,col,lit=False):
    r=list(pg.exterior.coords)[:-1]
    if y1>y0:
        for i in range(len(r)):
            a,b=r[i],r[(i+1)%len(r)];n=np.array([b[1]-a[1],0,a[0]-b[0]]);n=n/np.linalg.norm(n)
            if Polygon(pg).exterior.is_ccw is False:n=-n
            F.append(([np.array([a[0],y0,a[1]]),np.array([b[0],y0,b[1]]),np.array([b[0],y1,b[1]]),np.array([a[0],y1,a[1]])],n,col,1))
    F.append(([np.array([x,y1,z]) for x,z in r],np.array([0,1,0]),col,1))
eye=np.array([float(v) for v in sys.argv[1].split(',')]);tgt=np.array([float(v) for v in sys.argv[2].split(',')]);fov=float(sys.argv[3]);out=sys.argv[4]
W_,H_=1400,850
f=tgt-eye;f/=np.linalg.norm(f);r=np.cross(f,[0,1,0]);r/=np.linalg.norm(r);u=np.cross(r,f);k=W_/2/math.tan(math.radians(fov/2))
for q in L:
    n=q[2];v=list(map(float,q[3:]))
    if n in('CrashWall',):continue
    boxf(v[:3],v[3:6],v[6:9],v[9:12],v[12:15],(255,190,120) if n=='UnderLight' else tuple(v[15:]),.28 if n=='RailGlass' else 1)
for i in range(72):
    a=[math.radians(5*(i+j)) for j in(0,1)]
    P=lambda r_,A,y:np.array([C[0]+r_*math.cos(A),y,C[1]+r_*math.sin(A)])
    for r0 in range(165,239,37):
        F.append(([P(r0,a[0],75),P(r0,a[1],75),P(r0+37,a[1],75),P(r0+37,a[0],75)],np.array([0,1,0]),(78,78,86),1));F.append(([P(r0,a[0],71),P(r0,a[1],71),P(r0+37,a[1],71),P(r0+37,a[0],71)],np.array([0,-1,0]),(60,60,66),1))
    for r_,s in((239,1),(165,-1)): m_=np.array([math.cos(sum(a)/2),0,math.sin(sum(a)/2)])*s;F.append(([P(r_,a[0],71),P(r_,a[1],71),P(r_,a[1],75),P(r_,a[0],75)],m_,(150,150,150),1))
for x in M['pillar_spots']:boxf((x[0],41,x[2]),(1,0,0),(0,1,0),(0,0,1),(8,60,8),(190,188,182))
for b,q in B:
    if b[0]=='Shin_SlimShops' and abs(b[1]-1766)<1.5 and abs(b[3]-932)<1.5: continue
    if q.distance(Point(*C))<430 and not any(q.distance(LineString([(eye[0],eye[2]),(cx+dx,cz+dz)]))<6 for dx,dz in((-160,-110),(-205,-90),(-255,-95),(-160,120),(-205,100),(-255,110))): poly(q,15,15+S['kit'][b[0]][2],(96,104,132))

SS=2;NW=1400;NH=850
def clip(ps):
    o=[]
    for i in range(len(ps)):
        a,b=ps[i],ps[(i+1)%len(ps)];da,db=(a-eye)@f-3,(b-eye)@f-3
        if da>=0:o.append(a)
        if da*db<0:o.append(a+(b-a)*da/(da-db))
    return o
def pr(p): d=p-eye;zz=d@f;return ((W_/2+k*(d@r)/zz)*SS,(H_/2-k*(d@u)/zz)*SS,zz)
op,tr_=[],[]
from shapely.ops import triangulate
for b in G:
    for pg in getattr(b[2],'geoms',[b[2]]):
        for t in triangulate(pg):
            if pg.contains(t.centroid): F.append(([np.array([a,15.4,zz]) for a,zz in t.exterior.coords[:3]],np.array([0,1,0]),(46,48,58),1))
for ax in np.arange(C[0]-700,C[0]+700,100):
    for az in np.arange(C[1]-700,C[1]+700,100): F.append(([np.array([ax,15,az]),np.array([ax+100,15,az]),np.array([ax+100,15,az+100]),np.array([ax,15,az+100])],np.array([0,1,0]),(104,102,104),1))
for pts,n,col,al in F:
    if al==1 and n@(eye-pts[0])<=0: continue
    glow=col==(255,190,120)
    sh=1.0 if glow else .58+.28*n[1]+.12*n[0]+.1*n[2]
    cl=[min(1,v/255*sh) for v in col]
    q=clip(pts)
    if len(q)<3: continue
    q=[pr(p) for p in q]
    for i in range(1,len(q)-1,2):
        t=[q[0],q[i],q[i+1],q[min(i+2,len(q)-1)]]
        (op if al==1 else tr_).append((np.linalg.norm(np.mean(pts,0)-eye),t,cl,al))
tr_.sort(key=lambda a:-a[0]);A=op+tr_
import subprocess
inp=f"{W_*SS} {H_*SS} {len(A)}\n"+"\n".join(" ".join(f"{v:.4f}" for p in t for v in p)+" "+" ".join(f"{v:.3f}" for v in cl)+f" {al}" for _,t,cl,al in A)
raw=subprocess.run(['t/z'],input=inp.encode(),capture_output=True).stdout
im_=np.frombuffer(raw,np.float32).reshape(H_*SS,W_*SS,3)[:,:,::-1]
im_=cv2.resize(np.clip(im_*255,0,255).astype(np.uint8),(W_,H_),interpolation=cv2.INTER_AREA)
cv2.imwrite(out,im_)

import sys;sys.path.insert(0,'/home/claude/kita')
from kbase import *
import pickle,triangle
from shapely.geometry import Point,Polygon
from shapely import STRtree,contains_xy,distance as sdist,points as spts
out,N,J,nid=pickle.load(open('plan_m.pkl','rb'));R1=lambda v:round(float(v),1)
EXI=('ic1_ramp','k2','k4','kagero_pass','market_st','ridge_circuit','ridge_link','skyline_mid','spur')
RDX={r['id']:(LineString([(q[0],q[-1]) for q in r['points']]),r['width']) for r in R if r['id'] in EXI}
E=unary_union([l.buffer(w/2,cap_style=2) for l,w in RDX.values()])
LN={i:(LineString(q[:,[0,2]]),w,q) for i,w,q in out}
ROADY=lambda i,x,z:float(np.interp(RDX[i][0].project(Point(x,z)),np.r_[0,np.cumsum([math.dist((p[0],p[-1]),(q[0],q[-1])) for p,q in zip(PT[i],PT[i][1:])])],[p[1] for p in PT[i]]));PT={r['id']:r['points'] for r in R}
ROAD_Y=lambda x:float(ROADY('kagero_pass',x,-3150))
def pad(x,z,hw,hd,names):                      # a level place beside a lane, joined to it by a short piece of lane
    B=box(x-hw,z-hd,x+hw,z+hd);k=min((k for k in LN if k[3] in names),key=lambda k:LN[k][0].distance(B));l,w,q=LN[k];p=l.interpolate(l.project(Point(x,z)));y=float(q[int(np.argmin(np.hypot(q[:,0]-p.x,q[:,2]-p.y))),1]);print('pad',k,round(y,1),'ground',[R1(gy(x+a*hw,z+b*hd)) for a in(-1,0,1) for b in(-1,1)])
    return B,LineString([(p.x,p.y),(x,z)]).buffer(17),(lambda a,b_,y=y:y),y
CAB,PDK=pad(-776,-3420,48,30,'l'),pad(54,-3543,46,31,'r')
RX=228;q_=RDX['kagero_pass'][0].interpolate(RDX['kagero_pass'][0].project(Point(RX,-3150)));REST=box(RX-50,q_.y+20,RX+50,q_.y+32+48);print('rest',REST.bounds,ROAD_Y(RX-50),ROAD_Y(RX),ROAD_Y(RX+50))
PADS=[(CAB[0],CAB[2]),(PDK[0],PDK[2]),(REST,lambda x,z:ROAD_Y(x))]
U=unary_union([l.buffer(w/2) for l,w,_ in LN.values()]+[g_.buffer(-6).buffer(6) for g_ in(CAB[0],PDK[0],REST.difference(E))]+[CAB[1],PDK[1]])
near=E.intersection(U.buffer(60));A=unary_union([U,near]).buffer(11).buffer(-11).difference(E.buffer(-1.5));A=A.intersection(U.buffer(24))
A=A.buffer(-2).buffer(2);A=max(A.geoms,key=lambda g:g.area) if A.geom_type=='MultiPolygon' and 0 else A
gs=[g for g in getattr(A,'geoms',[A]) if g.area>600];print('pieces',[round(g.area) for g in gs])
def nearroad(x,z):
    p=Point(x,z);return min((l.distance(p)-w/2,i) for i,(l,w) in RDX.items())
SEAM=E.buffer(-1.5)
EXR=[(RDX[r['id']][0],r['width'],np.array([[q[0],q[-1],q[1]] for q in r['points']])) for r in R if r['id'] in EXI]
def roadh(x,z):
    b=(1e9,0)
    for l,w,A_ in EXR:
        d=l.distance(Point(x,z))-w/2
        if d<b[0]: s=np.r_[0,np.cumsum(np.hypot(*np.diff(A_[:,:2],axis=0).T))];b=(d,np.interp(l.project(Point(x,z)),s,A_[:,2]))
    return b[1]
# height of the surface: mean of the lanes near by, each at the point beside it
QS=[(l,w,np.r_[0,np.cumsum(np.hypot(np.diff(q[:,0]),np.diff(q[:,2])))],q[:,1]) for l,w,q in LN.values()]
def Y(x,z):
    p=Point(x,z);a=b=0
    for l,w,s,y in QS:
        d=l.distance(p)
        if d<w/2+22: k=max(1e-3,1-d/(w/2+22))**4;a+=k*np.interp(l.project(p),s,y);b+=k
    for g,y in PADS:
        d=g.distance(p)
        if d<18: k=8*(1-d/18)**4;a+=k*y(x,z);b+=k
    d,w_,l,A_=min(((l.distance(p)-w/2,w,l,A_) for l,w,A_ in EXR),key=lambda t:t[0])
    if d<10 or not b: k=6*max(.02,1-max(d,0)/10)**3;a+=k*roadh(x,z);b+=k
    return a/b
def ring(c):
    l=LineString(c);n=l.length;t=0;P=[];c=np.array(l.coords)[:-1]
    # long steps on straight pieces, short ones in bends
    while t<n-3:
        P.append(l.interpolate(t).coords[0]);st=12
        if REST.buffer(6).distance(l.interpolate(t))<1: t+=4;continue # close to the old road's edge, no slivers of it
        for s_ in(12,9,6,4):
            m=LineString([l.interpolate(t),l.interpolate(min(t+s_,n))]);st=s_
            if l.interpolate(min(t+s_/2,n)).distance(m)<.35: break
        t+=st
    return P
V=[];S=[];HO=[]
for g in gs:
    for k,r in enumerate([g.exterior,*g.interiors]):
        P=ring(r.coords);i0=len(V);V+=P;S+=[(i0+a,i0+(a+1)%len(P)) for a in range(len(P))]
        if k: HO.append(Polygon(r).representative_point().coords[0])
T=triangle.triangulate(dict(vertices=np.array(V),segments=np.array(S),holes=np.array(HO)),'pq8a260')
vx,tr=T['vertices'],T['triangles'];print('vertices',len(vx),'triangles',len(tr),'holes',len(HO))
seam=np.array([SEAM.distance(Point(v))<.05 for v in vx]);print('seam points',seam.sum())
# one smooth surface: near the lanes' heights, level across every lane, as little bent as possible, exact at the roads. Solved on a grid of 4, read at the corners
import scipy.sparse as sp,scipy.sparse.linalg as sl
CE=4;gx0,gz0=-1560,-4040;nx,nz=800,340;XX,ZZ=np.meshgrid(gx0+CE*np.arange(nx),gz0+CE*np.arange(nz));AB=A.buffer(8);IN=contains_xy(AB,XX.ravel(),ZZ.ravel());id_=-np.ones(nx*nz,int);id_[IN]=np.arange(IN.sum());n_=IN.sum()
rr,cc,vv,bb=[],[],[],[];k_=0
def eq(it,b,w):
    global k_
    for i,v in it: rr.append(k_);cc.append(i);vv.append(v*w)
    bb.append(b*w);k_+=1
def at(x,z):
    u,v=(x-gx0)/CE,(z-gz0)/CE;i,j=int(u),int(v);p,q=u-i,v-j;I=[(j*nx+i,(1-p)*(1-q)),(j*nx+i+1,p*(1-q)),((j+1)*nx+i,(1-p)*q),((j+1)*nx+i+1,p*q)];return [(id_[a],w) for a,w in I] if all(0<=a<nx*nz and id_[a]>=0 for a,_ in I) else None
for k in np.where(IN)[0]:
    for d in(1,nx):
        if k-d>=0 and k+d<nx*nz and id_[k-d]>=0 and id_[k+d]>=0: eq([(id_[k-d],1),(id_[k],-2),(id_[k+d],1)],0,2.2)
    if k+nx+1<nx*nz and min(id_[k+1],id_[k+nx],id_[k+nx+1])>=0: eq([(id_[k],1),(id_[k+1],-1),(id_[k+nx],-1),(id_[k+nx+1],1)],0,2.8)
allL=list(LN.items())
for i,(l,w,q) in allL:
    d=np.gradient(q[:,[0,2]],axis=0);d/=np.hypot(*d.T)[:,None]
    for k in range(len(q)):
        c=at(q[k,0],q[k,2])
        if not c: continue
        oth=min([o.distance(Point(q[k,0],q[k,2]))-W_/2 for j,(o,W_,_) in allL if j!=i]);eq(c,q[k,1],.7 if oth>8 else .35)
        for s_ in(-w/2,-w/4,w/4,w/2):
            e=at(q[k,0]-d[k,1]*s_,q[k,2]+d[k,0]*s_)
            if e: eq(c+[(a,-v) for a,v in e],0,1.2 if oth>16 else .5 if oth>4 else .12)
for x,z in zip(XX.ravel()[IN],ZZ.ravel()[IN]):
    p=Point(x,z);dd=E.distance(p)
    if dd<2.5: eq(at(x,z) or [(id_[int((z-gz0)/CE)*nx+int((x-gx0)/CE)],1)],roadh(x,z),5)
    for g_,y in PADS:
        if g_.contains(p): eq([(id_[int((z-gz0)/CE)*nx+int((x-gx0)/CE)],1)],y(x,z),3)
Mx=sp.csr_matrix((vv,(rr,cc)),shape=(k_,n_));sol=sl.spsolve((Mx.T@Mx+1e-9*sp.eye(n_)).tocsc(),Mx.T@np.array(bb))
def Y(x,z):
    c=at(x,z);return sum(sol[a]*v for a,v in c) if c else None
vy=np.array([roadh(*v) if s_ else Y(*v) for v,s_ in zip(vx,seam)],float);print('nan',np.isnan(vy).sum())
gd=np.full(nx*nz,np.nan);gd[IN]=sol;SURF=gd.reshape(nz,nx)
# slope of every triangle
nrm=[]
for a,b,c in tr:
    p,q,r=[np.array([vx[i][0],vy[i],vx[i][1]]) for i in(a,b,c)];n=np.cross(q-p,r-p);n/=np.linalg.norm(n);nrm.append(math.degrees(math.acos(abs(n[1]))))
nrm=np.array(nrm);print('steepest triangles deg',np.sort(nrm)[-8:].round(1),'over 9 deg:',(nrm>9).sum(),[tuple(vx[tr[k]].mean(0).round()) for k in np.argsort(nrm)[-5:]])
# creases across shared edges
ed={}
for k,t in enumerate(tr):
    for a,b in((0,1),(1,2),(2,0)): ed.setdefault(tuple(sorted((t[a],t[b]))),[]).append(k)
def nn(k):
    p,q,r=[np.array([vx[i][0],vy[i],vx[i][1]]) for i in tr[k]];n=np.cross(q-p,r-p);n/=np.linalg.norm(n);return n*np.sign(n[1])
cr=sorted((math.degrees(math.acos(min(1,float(nn(v[0])@nn(v[1]))))),e) for e,v in ed.items() if len(v)==2);print('creases deg',[round(c[0],1) for c in cr[-6:]],[tuple(vx[c[1][0]].round()) for c in cr[-4:]],'over 4:',sum(c[0]>4 for c in cr))
pickle.dump(dict(SURF=SURF,gx0=gx0,gz0=gz0,CE=CE,vx=vx,vy=vy,tr=tr,seam=seam,gs=gs,PADS=[(g_,float(y(g_.centroid.x,g_.centroid.y))) for g_,y in PADS],E=E),open('geo_m.pkl','wb'))
im=np.zeros((2040,4740,3),np.uint8)+30;P=lambda q:np.round((np.array(q)-[-1560,-4040])*1.5).astype(int)
for l,w in RDX.values(): cv2.polylines(im,[P(np.array(l.coords))],False,(110,110,110),int(w*1.5))
for k,t in enumerate(tr): cv2.fillPoly(im,[P(vx[t])],(90,150,190) if nrm[k]<8 else (60,60,230));cv2.polylines(im,[P(vx[t])],True,(40,70,90),1)
cv2.imwrite('mesh_m.png',cv2.resize(im,None,fx=.55,fy=.55,interpolation=cv2.INTER_AREA))
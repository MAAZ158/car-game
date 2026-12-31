import sys;sys.path.insert(0,'/home/claude/kita')
from kbase import *
import pickle
EXR_IDS=('k2','k1','kagero_pass','skyline_mid','skyline_summit','hill_climb')
from shapely.geometry import Point
G={r['id']:r for r in R}
def rl(i): return LineString([(p[0],p[-1]) for p in G[i]['points']])
def on(i,x,z):                      # nearest point of an existing road: x, z, height
    P=np.array([[p[0],p[1],p[-1]] for p in G[i]['points']]);k=int(np.argmin(np.hypot(P[:,0]-x,P[:,2]-z)));return (P[k,0],P[k,2],P[k,1])
from scipy.ndimage import gaussian_filter1d
WB=[w for w in pickle.load(open('/home/claude/mtn/webs_e.pkl','rb')) if w['name'] in('plateau_e','ktwo_e','hira')];N={};J={};W=[];used=set()
for w in WB:
    t=w['name'][0]
    for k,(a,b,q) in enumerate(w['L']):
        e=[]
        for c in(a,b):
            if c<w['n']: n=f'{t}{c}';N[n]=tuple(w['P'][c])
            else:
                n=f'{t}m{c}';x,z,rid=w['MO'][c-w['n']];J[n]=on(rid,x,z)
            e.append(n)
        l=LineString(q);m=max(3,round(l.length/12));P=np.array([l.interpolate(l.length*i/m).coords[0] for i in range(m+1)]);D_=P.copy()
        for c in(0,1): D_[:,c]=gaussian_filter1d(P[:,c],1.6,mode='nearest')
        D_[0],D_[-1]=P[0],P[-1];mid=D_[2:-2:2] if len(D_)>6 else D_[1:-1:2]
        W.append((f'mt_{t}{k+1}',28,[e[0],*[tuple(v) for v in mid],e[1]]))
def curve(P):
    P=np.array(P,float);d=np.r_[0,np.cumsum(np.sqrt(np.hypot(*np.diff(P,axis=0).T)))]
    from scipy.interpolate import CubicSpline
    cs=CubicSpline(d,P,bc_type='natural');q=cs(np.linspace(0,d[-1],1500));s=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))];n=max(4,round(s[-1]/8));t=np.linspace(0,s[-1],n+1);return np.c_[np.interp(t,s,q[:,0]),np.interp(t,s,q[:,1])]
C2={}
for i,w,L in W: C2[i]=curve([J[q][:2] if q in J else N[q] if isinstance(q,str) else q for q in L])
# heights: one system over all lanes: near the ground, smooth, at most GR steep; nodes shared; mouths fixed at the road's height
GR=.14;idx={};pts=[];fix={}
def pid(p):
    k=(round(p[0]/6),round(p[1]/6));return k
seg=[]
nodexy={k:np.array(v) for k,v in N.items()};nid={}
for i,w,L in W:
    q=C2[i];ids=[]
    for j,p in enumerate(q):
        ids.append(len(pts));pts.append(p)
    names=[a for a in L if isinstance(a,str)]
    for a in names:
        c=np.array(J[a][:2]) if a in J else nodexy[a];j=int(np.argmin(np.hypot(*(q-c).T)))
        if a in J:
            m=0 if j<len(q)/2 else len(q)-1;fix[ids[m]]=J[a][2]
        else: nid.setdefault(a,[]).append(ids[j])
    seg.append(ids)
pts=np.array(pts);g=np.array([gy(*p) for p in pts]);h=g.copy();root=np.arange(len(pts))
for a,l in nid.items(): root[l]=l[0]
E=[(a,b,np.hypot(*(pts[a]-pts[b]))) for ids in seg for a,b in zip(ids,ids[1:])];ea=np.array([e[0] for e in E]);eb=np.array([e[1] for e in E]);el=np.array([e[2] for e in E])
def tie():
    for a,l in nid.items(): h[l]=np.mean(h[l])
    for k,v in fix.items(): h[k]=v
from scipy.spatial import cKDTree
lid=np.concatenate([[k]*len(i) for k,i in enumerate(seg)]);pr=[(a,b) for a,b in cKDTree(pts).query_pairs(34) if lid[a]!=lid[b]]
pa=np.array([p[0] for p in pr]);pb=np.array([p[1] for p in pr]);pl=np.maximum(np.hypot(*(pts[pa]-pts[pb]).T)*.8,2)
Ea,Eb,El=np.r_[ea,pa],np.r_[eb,pb],np.r_[el,pl];
CV=np.zeros(len(pts))
for ids in seg:
    v=np.diff(pts[ids],axis=0);k=abs(np.diff(np.unwrap(np.arctan2(v[:,1],v[:,0]))))/8;CV[ids[1:-1]]=k
GRA=np.full(len(Ea),.13);GRA[:len(ea)][np.maximum(CV[ea],CV[eb])>1/48]=.095
cnt=np.zeros(len(h));np.add.at(cnt,Ea,1);np.add.at(cnt,Eb,1);wa,wb=.9/np.maximum(2,cnt[Ea]),.9/np.maximum(2,cnt[Eb])
EXR=[(LineString([(q[0],q[-1]) for q in r['points']]),r['width'],np.array([[q[0],q[-1],q[1]] for q in r['points']])) for r in R if r['id'] in EXR_IDS]
def roadh(x,z):
    best=(1e9,0)
    for l,w,A in EXR:
        d=l.distance(Point(x,z))-w/2
        if d<best[0]:
            k=int(np.argmin(np.hypot(A[:,0]-x,A[:,1]-z)));v=[];
            for j in (k-1,k):
                if 0<=j<len(A)-1: p0,p1=A[j],A[j+1];t=np.clip(((x-p0[0])*(p1[0]-p0[0])+(z-p0[1])*(p1[1]-p0[1]))/max(1e-9,(p1[0]-p0[0])**2+(p1[1]-p0[1])**2),0,1);q=p0+(p1-p0)*t;v.append((np.hypot(q[0]-x,q[1]-z),q[2]))
            best=(d,min(v)[1])
    return best
fix={}
for ids,(i,w,L) in zip(seg,W):
    for k in list(range(min(12,len(ids))))+list(range(max(0,len(ids)-12),len(ids))):
        d,y=roadh(*pts[ids[k]])
        if d<3: fix[ids[k]]=y
gs=g.copy()
for ids in seg: gs[ids]=np.convolve(np.r_[[g[ids[0]]]*3,g[ids],[g[ids[-1]]]*3],np.ones(7)/7,'valid')
for it in range(26000):
    if it<22000: h+=.35*(gs-h)
    for _ in range(1 if it<22000 else 1):
        l=np.zeros_like(h);c=np.zeros_like(h);np.add.at(l,ea,h[eb]);np.add.at(l,eb,h[ea]);np.add.at(c,ea,1);np.add.at(c,eb,1);h+=(.5 if it<22000 else .06 if it<24500 else .5)*(l/c-h)*(1 if it<24500 or it%25==0 else 0)
    for _ in range(4):
        d=h[Eb]-h[Ea];ex=np.sign(d)*np.maximum(abs(d)-GRA*El,0);mv=np.zeros_like(h);np.add.at(mv,Ea,ex*wa);np.add.at(mv,Eb,-ex*wb);h+=mv;tie()
out=[]
for (i,w,L),ids in zip(W,seg):
    q=pts[ids];y=h[ids];s=np.hypot(*np.diff(q,axis=0).T);gr=abs(np.diff(y))/s
    v=np.diff(q,axis=0);an=np.unwrap(np.arctan2(v[:,1],v[:,0]));k=abs(np.diff(an))/8;rad=1/max(k.max(),1e-6);off=y-g[ids]
    print(f'{i:7s} w{w} len {s.sum():5.0f} steepest {gr.max()*100:4.1f}% radius {rad:4.0f}  fill {off.max():4.1f} cut {off.min():5.1f}');out.append((i,w,np.c_[q[:,0],y,q[:,1]]))
print('total',sum(np.hypot(*np.diff(C2[i],axis=0).T).sum() for i,_,_ in W))
pickle.dump((out,N,J,nid),open('/home/claude/mtn/plan_e.pkl','wb'))
ls={i:LineString(q[:,[0,2]]) for i,w,q in out};ks=list(ls)
# clashes that are not nodes
for a in range(len(ks)):
    for b in range(a+1,len(ks)):
        x=ls[ks[a]].intersection(ls[ks[b]])
        for p in getattr(x,'geoms',[x]):
            if not p.is_empty and p.geom_type=='Point' and min(np.hypot(p.x-n[0],p.y-n[1]) for n in N.values())>25: print('cross',ks[a],ks[b],round(p.x),round(p.y))

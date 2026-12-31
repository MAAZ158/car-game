# lanes for the mountains: junctions on gentle ground, joined by the cheapest way that never climbs more than GMAX; every lane keeps away from the others
import sys;sys.path.insert(0,'/home/claude/kita')
from kbase import *
import pickle,heapq
from shapely.geometry import Point,Polygon
from scipy.spatial import Delaunay
import numba as nb
X0,Z0,C=-4750,-4750,10;H=np.load('/home/claude/mtn/h10.npy');HS=gaussian_filter(H,2.0).astype(np.float64);nz,nx=HS.shape;gz,gx=np.gradient(HS,C);SL=np.hypot(gx,gz);AX=gx;AZ=gz
RD={r['id']:(LineString([(p[0],p[-1]) for p in r['points']]),r['width'],np.array([[p[0],p[-1],p[1]] for p in r['points']])) for r in R if len(r['points'])>1}
DIR=np.array([(3,0),(3,1),(2,2),(1,3),(0,3),(-1,3),(-2,2),(-3,1),(-3,0),(-3,-1),(-2,-2),(-1,-3),(0,-3),(1,-3),(2,-2),(3,-1)]);LEN=np.hypot(*DIR.T)*C
@nb.njit(cache=True)
def astar(HS,AX,AZ,BL,DIR,LEN,s,t,ds,GM,CWT):
    nz,nx=HS.shape;big=1e18;G=np.full((nz,nx,16),big);PR=np.full((nz,nx,16),-1,np.int64);hp=[(0.0,0.0,0)];hp.pop()
    for d in range(16):
        if ds>=0 and min((d-ds)%16,(ds-d)%16)>2: continue
        G[s[1],s[0],d]=0;heapq.heappush(hp,(0.0,0.0,(s[1]*nx+s[0])*16+d))
    while hp:
        f,g,k=heapq.heappop(hp);d=k%16;c=k//16;i=c%nx;j=c//nx
        if g>G[j,i,d]+1e-9: continue
        if abs(i-t[0])<=1 and abs(j-t[1])<=1: return k,g,PR
        for e in range(-2,3):
            q=(d+e)%16;a=i+DIR[q,0];b=j+DIR[q,1]
            if a<2 or b<2 or a>=nx-2 or b>=nz-2: continue
            ma=(i+a)//2;mb=(j+b)//2;bl=max(BL[b,a],BL[mb,ma])
            if bl>=9 and not (abs(a-t[0])<=5 and abs(b-t[1])<=5) and not (abs(a-s[0])<=5 and abs(b-s[1])<=5): continue
            L=LEN[q];gr=abs(HS[b,a]-HS[j,i])/L
            ux=DIR[q,0]*10/L;uz=DIR[q,1]*10/L;cr=abs(-uz*AX[b,a]+ux*AZ[b,a])
            if gr>GM or cr>.80: continue
            w=g+L*(1+2.2*(gr/.12)**3+CWT*max(0,cr-.12)**1.3+(bl if bl<9 else 3)+.55*abs(e))
            if w<G[b,a,q]-1e-9: G[b,a,q]=w;PR[b,a,q]=k;heapq.heappush(hp,(w+np.hypot(a-t[0],b-t[1])*10,w,(b*nx+a)*16+q))
    return -1,big,PR
import heapq
def cell(p): return (int(round((p[0]-X0)/C)),int(round((p[1]-Z0)/C)))
XX,ZZ=np.meshgrid(X0+C*np.arange(nx),Z0+C*np.arange(nz))
from shapely import distance as sd,points as sp_
PT=sp_(XX,ZZ)
BASE=np.zeros((nz,nx))
BASE[(XX>-3425)&(XX<-3298)&(ZZ>-3590)&(ZZ<-3290)]=9 # shrine and its gates
for i,(l,w,_) in RD.items():
    if l.distance(box(X0,Z0,4750,-2500))<200: d=sd(PT,l)-w/2;BASE[d<24]=9;BASE=np.where((d>=24)&(d<60),np.maximum(BASE,1.0),BASE)
def near(d,lo,hi,v): return np.where(d<lo,9,np.where(d<hi,v,0))
def hand(name,N,MO_,E,GM=.17,CWT=4.,PAR=44,width=28):
    keys=list(N);MO=[];P=[N[k] for k in keys]
    for k,(i,x,z) in MO_.items(): l,w,A=RD[i];q=l.interpolate(l.project(Point(x,z)));P.append((q.x,q.y));MO.append((q.x,q.y,i));keys.append(k)
    n=len(N);BL=BASE.copy();L=[]
    for e in E:
        a,b=[keys.index(k) for k in e.split('-')];B_=BL.copy()
        for k in(a,b): dd=np.hypot(XX-P[k][0],ZZ-P[k][1]);B_=np.where((dd<50)&(BASE<9),np.minimum(B_,2.0),B_);B_=np.where(dd<80,np.minimum(B_,2.0),B_) if k>=n else B_
        k,g,PR=astar(HS,AX,AZ,B_,DIR,LEN,cell(P[a]),cell(P[b]),-1,GM,CWT)
        if k<0 or g>3.2e3: print('NO WAY',e);continue
        way=[]
        while k>=0: c=k//16;way.append((X0+C*(c%nx),Z0+C*(c//nx)));k=PR[c//nx,c%nx,k%16]
        way=[P[a]]+way[::-1][1:-1]+[P[b]];L.append((a,b,way));print(e,round(math.dist(P[a],P[b])),round(LineString(way).length),end='  ');BL=np.maximum(BL,near(sd(PT,LineString(way)),PAR,PAR+26,.8))
    print(name,len(L),round(sum(LineString(q[2]).length for q in L)));return dict(name=name,P=P,n=n,L=L,MO=MO,width=width,poly=None)
def drawn(name,N,MO_,WY):
    keys=list(N);P=[N[k] for k in keys];MO=[]
    for k,(i,x,z) in MO_.items(): l,w,A=RD[i];q=l.interpolate(l.project(Point(x,z)));P.append((q.x,q.y));MO.append((q.x,q.y,i));keys.append(k)
    L=[(keys.index(w[0]),keys.index(w[-1]),spl([P[keys.index(q)] if isinstance(q,str) else q for q in w],80).tolist() if hasattr(spl([(0,0),(1,1),(2,0)],5),'tolist') else list(spl([P[keys.index(q)] if isinstance(q,str) else q for q in w],80))) for w in WY]
    print(name,len(L),round(sum(LineString(q[2]).length for q in L)));return dict(name=name,P=P,n=len(N),L=L,MO=MO,width=28,poly=None)
def web(name,poly,roads,step,seed,width=28,extra=(),GM=.18,lim=.42,CWT=11.,PAR=46):
    """poly: area; roads: [(id, x, z)] wished mouths"""
    rn=np.random.RandomState(seed);PO=Polygon(poly);N=[];
    keep=prep(PO);cand=[]
    for _ in range(6000):
        x,z=rn.uniform(PO.bounds[0],PO.bounds[2]),rn.uniform(PO.bounds[1],PO.bounds[3])
        if not keep.contains(Point(x,z)): continue
        i,j=cell((x,z))
        if BASE[j-3:j+4,i-3:i+4].max()>=1: continue
        cand.append((SL[j-3:j+4,i-3:i+4].mean()+rn.uniform(0,.09),x,z))
    for s_,x,z in sorted(cand):
        if s_<lim and all(math.hypot(x-a,z-b)>step for a,b in N): N.append((x,z))
    MO=[]
    for i,x,z in roads:
        l,w,A=RD[i];q=l.interpolate(l.project(Point(x,z)));MO.append((q.x,q.y,i))
    P=N+[m[:2] for m in MO];tri=Delaunay(np.array(P));E=set()
    for t in tri.simplices:
        for a,b in((0,1),(1,2),(0,2)): E.add(tuple(sorted((int(t[a]),int(t[b])))))
    E=[(math.dist(P[a],P[b]),a,b) for a,b in E if not(a>=len(N) and b>=len(N))];E=[e for e in E if e[0]<step*2.4]
    deg=[0]*len(P);L=[];BL=BASE.copy();dirs={k:[] for k in range(len(P))}
    par=list(range(len(P)));
    def f(a):
        while par[a]!=a: a=par[a]
        return a
    for rnd in range(4):
        for d,a,b in sorted(E,key=lambda e:(rnd!=0 or max(e[1:])<len(N),e[0])):
            if (a,b) in [(q[0],q[1]) for q in L]: continue
            same=f(a)==f(b)
            if rnd==0 and same or rnd==1 and (deg[a]>=3 or deg[b]>=3) or rnd==2 and (deg[a]>=4 or deg[b]>=4): continue
            if max(a,b)>=len(N) and deg[max(a,b)]>=1: continue
            B_=BL.copy();r=8
            for k in(a,b):
                i,j=cell(P[k]);dd=np.hypot(XX-P[k][0],ZZ-P[k][1]);B_=np.where((dd<62)&(BASE<9),np.minimum(B_,2.0),B_)
                if k>=len(N): B_=np.where(dd<95,np.minimum(B_,2.0),B_)
            k,g,PR=astar(HS,AX,AZ,B_,DIR,LEN,cell(P[a]),cell(P[b]),-1,GM,CWT)
            if k<0: continue
            way=[];
            while k>=0: c=k//16;way.append((X0+C*(c%nx),Z0+C*(c//nx)));k=PR[c//nx,c%nx,k%16]
            way=[P[a]]+way[::-1][1:-1]+[P[b]];ln=sum(math.dist(u,v) for u,v in zip(way,way[1:]))
            if ln>d*(4.0 if rnd==0 else 2.6): continue
            # angle to the lanes that already leave the same junction
            ok=True
            for k_,w_ in((a,way),(b,way[::-1])):
                q=w_[min(3,len(w_)-1)];an=math.atan2(q[1]-P[k_][1],q[0]-P[k_][0])
                if any(abs((an-o+math.pi)%(2*math.pi)-math.pi)<.75 for o in dirs[k_]): ok=False
            if not ok: continue
            for k_,w_ in((a,way),(b,way[::-1])): q=w_[min(3,len(w_)-1)];dirs[k_].append(math.atan2(q[1]-P[k_][1],q[0]-P[k_][0]))
            L.append((a,b,way));deg[a]+=1;deg[b]+=1;par[f(a)]=f(b);dl=sd(PT,LineString(way));BL=np.maximum(BL,near(dl,PAR,PAR+30,.8))
    # dead ends inside go
    while True:
        dg=[0]*len(P)
        for a,b,_ in L: dg[a]+=1;dg[b]+=1
        M=[q for q in L if not any(dg[k]==1 and k<len(N) for k in q[:2])]
        if len(M)==len(L): break
        L=M
    roots={f(k) for q in L for k in q[:2] if k>=len(N)};L=[q for q in L if f(q[0]) in roots]
    comp={}
    for a,b,w in L: comp.setdefault(f(a),0);comp[f(a)]+=1
    print(name,'junctions',len({k for q in L for k in q[:2] if k<len(N)}),'mouths',sorted({MO[k-len(N)][2]+str(round(P[k][0])) for q in L for k in q[:2] if k>=len(N)}),'lanes',len(L),'length',round(sum(LineString(q[2]).length for q in L)),'pieces',comp)
    return dict(name=name,P=P,n=len(N),L=L,MO=MO,width=width,poly=poly)
WEBS=[
 drawn('valley',dict(m1=(-3240,-3488),m3=(-3110,-3478),m6=(-2890,-3388),m9=(-2690,-3300),u3=(-3035,-3556),u6=(-2790,-3425)),
  dict(s2=('shrine_rd_2',-3085,-3246),s4=('shrine_rd_2',-2745,-3180)),
  [('s2',(-3075,-3300),(-3035,-3335),(-3070,-3385),(-3150,-3432),(-3215,-3450),'m1'),('m1',(-3180,-3500),'m3'),('m3',(-3040,-3452),(-2960,-3422),'m6'),('s4',(-2755,-3245),(-2795,-3310),(-2840,-3352),'m6'),
   ('m1',(-3258,-3535),(-3215,-3560),(-3120,-3545),'u3'),('u3',(-2960,-3528),(-2870,-3475),'u6'),('u6',(-2700,-3405),(-2620,-3408),(-2578,-3372),(-2590,-3325),(-2640,-3303),'m9'),('m9',(-2760,-3330),(-2820,-3358),'m6')]),
 web('plateau_w',[(-3080,-4640),(-3000,-4080),(-2300,-3960),(-1560,-4060),(-1560,-4640)],[('skyline_w',-3080,-3890),('skyline_w',-2650,-3790),('skyline_w',-2200,-3980),('skyline_w',-1750,-4000),('skyline_w',-2420,-3900),('skyline_w',-1950,-4020),('skyline_w',-2850,-3820)],150,14,lim=.5,CWT=6.),
 web('lake_s',[(-1480,-3480),(-560,-3480),(-420,-3150),(-560,-2990),(-1000,-3130),(-1500,-3130)],[('kagero_pass',-1250,-3080),('kagero_pass',-900,-3010),('kagero_pass',-250,-2930),('k4',-1450,-3180),('kagero_pass',-1050,-3050),('ridge_circuit',-240,-3500)],135,5,CWT=8.),
 web('pass_s',[(-930,-2920),(-300,-2820),(50,-2960),(400,-3080),(700,-2980),(740,-2720),(-930,-2720)],[('market_st',-1000,-2790),('kagero_pass',-700,-2900),('kagero_pass',-200,-2900),('kagero_pass',150,-3120),('kagero_pass',560,-3110),('ue_x',0,0)][:5],140,6),
 web('k2',[(620,-3780),(620,-3400),(1000,-3500),(1350,-3640),(1520,-3840),(1100,-3880)],[('ridge_circuit',640,-3650),('k2',1150,-3380),('k2',1450,-3560),('k2',1300,-3850),('skyline_mid',900,-3950)],135,7,lim=.6,CWT=5.),
 web('k2_e',[(1050,-3280),(1500,-3560),(1850,-3700),(2000,-3350),(1950,-3130),(1450,-2960)],[('k2',1300,-3430),('k2',1050,-3130),('k2',1350,-2940),('kagero_pass',1500,-2850),('kagero_pass',1900,-3050),('k1',2060,-3300)],140,8,lim=.5,CWT=6.),
 web('plateau_e',[(1650,-4640),(1650,-4150),(2150,-3750),(2620,-3780),(2700,-4300),(2700,-4640)],[('skyline_mid',1700,-4050),('skyline_mid',2050,-3780),('skyline_mid',2350,-3570),('skyline_summit',2760,-3900),('skyline_summit',2750,-4250),('skyline_mid',1450,-4100)],165,9),
]
pickle.dump(WEBS,open('/home/claude/mtn/webs.pkl','wb'))
im=cv2.imread('/tmp/sl.png');PX=lambda p:(int((p[0]-X0)/C*2),int((p[1]-Z0)/C*2))
for w in WEBS:
    for a,b,q in w['L']: cv2.polylines(im,[np.array([PX(v) for v in q])],False,(255,0,255),5)
cv2.imwrite('/tmp/webs.png',im)

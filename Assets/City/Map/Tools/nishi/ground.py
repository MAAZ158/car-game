# Nishi, step 1: one smooth height surface H for streets, lots, river; writes Data/nishi_ground.json
import sys,json,random,math;sys.path.insert(0,'/home/claude/mid')
from base import *
import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.interpolate import splprep,splev
from shapely import affinity
from shapely.prepared import prep
random.seed(8)
X0,Z0,NX,NZ=-2400,1120,270,510   # grid of 4
xs=X0+4*np.arange(NX);zs=Z0+4*np.arange(NZ)
T=np.array([[gy(x,z) for x in xs] for z in zs])
gl={r['id']:r for r in R};line={i:LineString([(a[0],a[-1]) for a in r['points']]) for i,r in gl.items()}
area=box(-2420,1100,-1300,3180)
ex={i:line[i].buffer(r['width']/2,cap_style=2) for i,r in gl.items() if i!='ginmon_ug' and line[i].intersects(area)}
EX=unary_union(list(ex.values()))
# offsets on the roads that exist, spread into the land around with a reach of about 50
S=gaussian_filter(np.pad(T,20,mode='edge'),4)[20:-20,20:-20]
fix=np.zeros(T.shape,bool);off=np.zeros(T.shape)
for i,g in ex.items():
    pg=prep(g.buffer(5));P=np.array([a for a in gl[i]['points']]);l=line[i];s=np.r_[0,np.cumsum(np.hypot(np.diff(P[:,0]),np.diff(P[:,2])))]
    x0,z0,x1,z1=g.bounds
    for b in range(max(0,int((z0-Z0)//4)),min(NZ,int((z1-Z0)//4)+2)):
        for a in range(max(0,int((x0-X0)//4)),min(NX,int((x1-X0)//4)+2)):
            p=Point(xs[a],zs[b])
            if pg.contains(p): fix[b,a]=True;off[b,a]=np.interp(l.project(p),s,P[:,1])-S[b,a]
lam=(4/50)**2;O=off.copy()
for _ in range(1500):
    Q=np.pad(O,1,mode='edge');N=(Q[:-2,1:-1]+Q[2:,1:-1]+Q[1:-1,:-2]+Q[1:-1,2:])/(4+lam);O=np.where(fix,off,N)
HG=S+O+np.where(fix,0,.12);HG=np.where(fix,HG,gaussian_filter(HG,1.2))
def H(x,z):
    u,v=(x-X0)/4,(z-Z0)/4;i=min(max(int(u),0),NX-2);j=min(max(int(v),0),NZ-2);a,b=u-i,v-j
    return float((HG[j,i]*(1-a)+HG[j,i+1]*a)*(1-b)+(HG[j+1,i]*(1-a)+HG[j+1,i+1]*a)*b)
d=HG-T;print('H minus ground',round(d.min(),2),round(d.max(),2),round(np.abs(d).mean(),2))
n1=np.array(sorted([(a[-1],a[0]) for a in gl['nishi_1']['points']]))
fz=lambda z:float(np.interp(z,[-200,-36,57,339,470,560],[480,1150,1528,2612,3125,3480]))
def M(x,z): Z=fz(z);return (float(np.interp(Z,n1[:,0],n1[:,1]))+(x+89)*3.57,Z)
def spl(P,n=90):
    P=np.array(P,float)
    if len(P)<3: return P
    t,_=splprep(P.T,s=0,k=min(3,len(P)-1));return np.array(splev(np.linspace(0,1,n),t)).T
m=lambda q:[M(*p) for p in q]
# river
rv=[(-93,-170),(-67,-171),(-42,-167),(-14,-166),(-3,-159),(2,-150),(3,-128),(9,-117),(21,-119),(60,-129),(96,-138)]
_c=np.array([[p.x,p.y] for p in (lambda l:[l.interpolate(i*3) for i in range(int(l.length//3))])(LineString(spl(m([(x,z+407) for x,z in rv]),240)))])
from scipy.ndimage import gaussian_filter1d
_c=gaussian_filter1d(_c,17,axis=0,mode='nearest');_d=np.gradient(_c,axis=0);_e=np.gradient(_d,axis=0);print('tightest bend of the river, radius',round(1/np.abs((_d[:,0]*_e[:,1]-_d[:,1]*_e[:,0])/np.hypot(*_d.T)**3).max()))
RL=LineString(_c).intersection(box(-2087,2000,-1547,2700))
if RL.geom_type!='LineString': RL=max(RL.geoms,key=lambda q:q.length)
if RL.coords[0][0]>RL.coords[-1][0]: RL=LineString(list(RL.coords)[::-1])
# streets: id, width, points, class (0 main, 1 lane, 2 strip, 3 drive)
ST=[]
ST.append(['nishi_lane_main',36,spl(m([(17,57),(17,64),(22,82),(26,110),(28,141),(28,194),(29,230),(29,282),(29,339)])),0])
ST.append(['nishi_lane_south',36,spl(m([(26,339),(23,400),(21,440),(17,470)])),0])
ST.append(['nishi_middle',42,spl(m([(-89,128),(-30,137),(28,141),(60,143),(85,139)])),0])
o=RL.parallel_offset(37,'left',join_style=1);o=o if o.centroid.y<RL.centroid.y else RL.parallel_offset(37,'right',join_style=1)
oc=list(o.coords);oc=oc if oc[0][0]<oc[-1][0] else oc[::-1]
main=LineString(ST[0][2]);bw=[]
for p in oc:
    if p[1]>2322 or p[0]>-1760: break
    bw.append(p)
xm=main.intersection(LineString([(-1900,2356),(-1500,2356)])).x
b0=np.array(bw)[::6];ST.append(['nishi_river_w',30,spl([(-2130,b0[0][1]-2)]+[tuple(p) for p in b0]+[(xm-34,2352),(xm,2358)]),0])
be=[p for p in oc if p[0]>xm+45][::8];ST.append(['nishi_river_e',30,spl([(xm,2364)]+be+[(-1500,be[-1][1]-8)]),0])
for k,q in enumerate([[(-89,92),(-60,95),(-31,96),(-28,96)],[(-55,57),(-51,70),(-32,72),(-31,96),(-30,137)],[(24,84),(55,87),(85,90)],[(-29,137),(-30,180),(-30,232)],[(-89,190),(-60,191),(-30,194)],[(-30,202),(-14,207),(28,208)],[(28,194),(60,196),(85,199)],[(28,214),(50,214),(66,218),(67,236),(85,240)],
    [(-89,28),(-68,44),(-46,37),(-38,30),(-38,-36)],[(-38,28),(-23,32),(8,32),(17,45),(17,57)],[(14,36),(9,-36)],[(-29,339),(-29,400),(-29,470)],[(-29,365),(-44,366),(-52,400),(-56,420),(-87,424)],[(22,404),(-29,404)],[(29,303),(56,304),(85,301)]]): ST.append([f'nishi_lane_{k+1}',22,spl(m(q)),1])
sx=-2295;ST.append(['nishi_strip',54,np.array([(sx,1792),(sx,2618)],float),2])
lots={'meet':[(-1696,2700),(-1352,2700),(-1352,2956),(-1400,2956),(-1400,3004),(-1464,3004),(-1464,3036),(-1696,3036)],'pits':[(-2270,2120),(-2184,2120),(-2184,2512),(-2270,2512)],'used':[(-2084,2764),(-2022,2764),(-2022,2932),(-2084,2932)],'mall':[(-1704,1244),(-1548,1244),(-1548,1444),(-1704,1444)],'wash':[(-1886,1216),(-1808,1216),(-1808,1352),(-1886,1352)],'pitch':[(-2084,2436),(-2000,2436),(-2000,2552),(-2084,2552)],'play':[(-1892,2512),(-1840,2512),(-1840,2552),(-1892,2552)]}
LP={k:Polygon(v) for k,v in lots.items()}
lx=lambda z:main.intersection(LineString([(-1950,z),(-1450,z)])).x
so=LineString(ST[1][2]);sxz=lambda z:so.intersection(LineString([(-1950,z),(-1450,z)])).x
for a in [('meet_w',28,[(sxz(2800),2800),(-1690,2800)]),('meet_n',28,[(-1480,2600),(-1480,2706)]),('meet_s',28,[(-1580,3030),(-1580,3125)]),('used_w',26,[(-2126,2850),(-2078,2850)]),('mall_e',26,[(-1552,1410),(-1500,1410)]),('wash_n',30,[(-1847,1222),(-1847,1160)]),('wash_s',22,[(-1847,1346),(-1847,1440)])]: ST.append(['nishi_'+a[0],a[1],np.array(a[2],float),3])
l11=LineString(ST[[s[0] for s in ST].index('nishi_lane_11')][2]);q=l11.intersection(LineString([(-1900,1390),(-1600,1390)]));ST.append(['nishi_mall_w',26,np.array([(q.x,1390),(-1698,1390)]),3])
# cut at the streets that exist; lower classes end just inside higher ones
order={0:0,2:0,1:1,3:2};done=[];out=[]
EC=EX.buffer(1.5)
def pieces(l,cut,mn=22):
    l=l.difference(cut);return [g for g in getattr(l,'geoms',[l]) if g.length>mn]
prio=['nishi_lane_main','nishi_lane_south','nishi_strip','nishi_middle','nishi_river_w','nishi_river_e']+[s[0] for s in ST if s[3]==1]+[s[0] for s in ST if s[3]==3]
poly={}
for n in prio:
    s=next(s for s in ST if s[0]==n);l=LineString(s[2]);cut=EC
    for pn,(pw,pl) in poly.items():
        if pl.distance(l)<pw/2: cut=cut.union(pl.buffer(max(pw/2-4,2),cap_style=2))
    for k,g in enumerate(pieces(l,cut,8 if s[3]==3 else 22)):
        nm=n if k==0 else n+'_'+'bcd'[k-1];out.append([nm,s[1],g,s[3]])
    for q in out:
        if q[0].startswith(n) and q[0] not in poly and (q[0]==n or q[0][len(n)]=='_' and len(q[0])==len(n)+2): poly[q[0]]=(q[1],q[2])
AS={n:g.buffer(w/2,cap_style=2) for n,(w,g) in poly.items()}
LU=unary_union(list(LP.values()));bridges=[]
streets=[]
for n,w,g,c in out:
    g=g.simplify(.35);C=list(g.coords);P=[C[0]]
    for a,b in zip(C,C[1:]):
        L=math.hypot(b[0]-a[0],b[1]-a[1]);k=max(1,round(L/(18 if c!=1 else 16)))
        P+=[(a[0]+(b[0]-a[0])*i/k,a[1]+(b[1]-a[1])*i/k) for i in range(1,k+1)]
    Q=[P[0]] # no very short ones
    for p in P[1:-1]:
        if math.hypot(p[0]-Q[-1][0],p[1]-Q[-1][1])>5 and math.hypot(p[0]-P[-1][0],p[1]-P[-1][1])>5: Q.append(p)
    Q.append(P[-1]);lift={0:.06,2:.05,1:.03,3:.01}[c]
    others=unary_union([a for k,a in AS.items() if k!=n]+[EX]);oth=prep(others.buffer(.5));wo=prep(unary_union([others,LU]).buffer(1))
    pts=[];seg=[]
    for i,p in enumerate(Q):
        a,b=Q[max(i-1,0)],Q[min(i+1,len(Q)-1)];L=math.hypot(b[0]-a[0],b[1]-a[1]);dx,dz=(b[0]-a[0])/L,(b[1]-a[1])/L
        hr,hl=H(p[0]-dz*w*.4,p[1]+dx*w*.4),H(p[0]+dz*w*.4,p[1]-dx*w*.4);pts.append([round(p[0],2),round(p[1],2),round((hr+hl)/2+lift,3),round((hr-hl)/(w*.8),4)])
    for a,b in zip(Q,Q[1:]):
        L=math.hypot(b[0]-a[0],b[1]-a[1]);dx,dz=(b[0]-a[0])/L,(b[1]-a[1])/L;f=0
        for bit,sd in((1,1),(2,-1)):   # 1 right edge free, 2 left edge free
            if not any(oth.contains(Point(a[0]+(b[0]-a[0])*t-dz*sd*(w/2+.5),a[1]+(b[1]-a[1])*t+dx*sd*(w/2+.5))) for t in(.1,.5,.9)): f|=bit
            if not any(wo.contains(Point(a[0]+(b[0]-a[0])*t-dz*sd*u,a[1]+(b[1]-a[1])*t+dx*sd*u)) for t in(.05,.5,.95) for u in(w/2+1,w/2+7)): f|=bit*4
        mid=Point((a[0]+b[0])/2,(a[1]+b[1])/2)
        if not oth.contains(mid): f|=16
        seg.append(f)
    ends=[0,0]
    for k,(p,q) in enumerate(((Q[0],Q[1]),(Q[-1],Q[-2]))):
        if EX.distance(Point(p))<3: ends[k]=1
    streets.append(dict(id=n,w=w,c=c,p=pts,f=seg,e=ends))
gr=max(abs(a[2]-b[2])/math.hypot(a[0]-b[0],a[1]-b[1]) for s in streets for a,b in zip(s['p'],s['p'][1:]));print(len(streets),'streets',sum(len(s['f']) for s in streets),'pieces, steepest',round(gr*100,1),'%, roads joined',sum(sum(s['e']) for s in streets))
print([(s['id'],round(poly[s['id']][1].length),s['e']) for s in streets])
AS_=unary_union(list(AS.values()));LUr=LU
# lots: tiles of 32 on the same surface
tiles=[];COL={'meet':1,'pits':2,'used':2,'mall':2,'wash':2,'pitch':3,'play':4}
def plane(x0,z0,x1,z1):
    a=(H(x1,z0)+H(x1,z1)-H(x0,z0)-H(x0,z1))/2/(x1-x0);b=(H(x0,z1)+H(x1,z1)-H(x0,z0)-H(x1,z0))/2/(z1-z0);return a,b,(H(x0,z0)+H(x1,z0)+H(x0,z1)+H(x1,z1))/4
TP=[]
for k,q in LP.items():
    X=sorted({p[0] for p in lots[k]});Z=sorted({p[1] for p in lots[k]})
    def fine(A):
        o=[A[0]]
        for a,b in zip(A,A[1:]): n=max(1,round((b-a)/34));o+=[a+(b-a)*i/n for i in range(1,n+1)]
        return o
    X,Z=fine(X),fine(Z)
    for x0,x1 in zip(X,X[1:]):
        for z0,z1 in zip(Z,Z[1:]):
            if not q.contains(Point((x0+x1)/2,(z0+z1)/2)): continue
            a,b,y=plane(x0,z0,x1,z1);f=0
            for bit,(px,pz) in {1:(x1+3,(z0+z1)/2),2:(x0-3,(z0+z1)/2),4:((x0+x1)/2,z1+3),8:((x0+x1)/2,z0-3)}.items():
                if not q.contains(Point(px,pz)) and not AS_.contains(Point(px,pz)): f|=bit
            tiles.append([round(x0,2),round(z0,2),round(x1,2),round(z1,2),round(y,3),round(a,5),round(b,5),COL[k],f]);TP.append((x0,z0,x1,z1,a,b,y))
def TY(x,z):
    for x0,z0,x1,z1,a,b,y in TP:
        if x0<=x<=x1 and z0<=z<=z1: return y+a*(x-(x0+x1)/2)+b*(z-(z0+z1)/2)
    return H(x,z)
# river in sections of 14: tops of both banks, bed
n=round(RL.length/14);SP=[RL.interpolate(i/n,normalized=True) for i in range(n+1)]
top=[min(H(p.x,p.y+s*19) for s in(-1,1)) for p in SP];bed=gaussian_filter(np.array(top),4)-12.2;bed=np.minimum.accumulate(bed)
mb=AS['nishi_lane_main'].buffer(9);ramps=[];foot=[]
def rampat(x):
    p=min(SP,key=lambda q:abs(q.x-x));s=RL.project(p);a,b=RL.interpolate(s-6),RL.interpolate(s+6);L=math.hypot(b.x-a.x,b.y-a.y);dx,dz=(b.x-a.x)/L,(b.y-a.y)/L;nx,nz=(-dz,dx) if dx>0 else (dz,-dx);return p,nx,nz,s
riv=[];
for x in(-2030,-1606):
    p,nx,nz,s=rampat(x);L=62;e=(p.x+nx*(17+L),p.y+nz*(17+L));by=float(np.interp(s,np.linspace(0,RL.length,n+1),bed));ramps.append([round(p.x+nx*15,2),round(p.y+nz*15,2),round(by,2),round(e[0],2),round(e[1],2),round(H(*e)+.05,2)]);print('ramp',x,'height',round(H(*e)-by,1),'grade',round((H(*e)-by)/64*100),'%, end to streets',round(AS_.distance(Point(e)),1))
rp=[LineString([(r[0],r[1]),(r[3],r[4])]).buffer(9.5,cap_style=2) for r in ramps]
for x in(-2068,-1950,-1566)[1:]:
    p,nx,nz,s=rampat(x);a=(p.x-nx*21,p.y-nz*21);b=(p.x+nx*27,p.y+nz*27);foot.append([round(a[0],2),round(a[1],2),round(H(*a)+.1,2),round(b[0],2),round(b[1],2),round(H(*b)+.1,2)])
fb=[LineString([(f[0],f[1]),(f[3],f[4])]).buffer(5) for f in foot]
for i in range(n):
    a,b=SP[i],SP[i+1];L=math.hypot(b.x-a.x,b.y-a.y);dx,dz=(b.x-a.x)/L,(b.y-a.y)/L;f=0;hs=[]
    pa,pb=SP[max(i-1,0)],SP[min(i+2,n)]
    t1=math.degrees(math.acos(max(-1,min(1,((a.x-pa.x)*dx+(a.y-pa.y)*dz)/max(math.hypot(a.x-pa.x,a.y-pa.y),1e-6)))) if i else 0);t2=math.degrees(math.acos(max(-1,min(1,((pb.x-b.x)*dx+(pb.y-b.y)*dz)/max(math.hypot(pb.x-b.x,pb.y-b.y),1e-6)))) if i<n-1 else 0)
    for bit,sd in((1,1),(2,-1)): # 1 right (south, park), 2 left (north, road)
        c=lambda t,o:Point(a.x+(b.x-a.x)*t-dz*sd*o,a.y+(b.y-a.y)*t+dx*sd*o)
        hs.append([round(H(c(0,21).x,c(0,21).y),2),round(H(c(1,21).x,c(1,21).y),2)])
        if any(q.contains(c(t,19)) for q in rp for t in(.05,.5,.95)): f|=bit          # open: ramp
        if any(mb.contains(c(t,19)) for t in(.1,.5,.9)): f|=bit*4                    # under the bridge: no coping, no rail
        if any(q.contains(c(t,19)) for q in fb for t in(.05,.5,.95)): f|=bit*16      # footbridge: no rail
    riv.append([round(a.x,2),round(a.y,2),round(bed[i],2),round(b.x,2),round(b.y,2),round(bed[i+1],2),*hs[0],*hs[1],f,round(max(t1,t2),1)])
print('river',round(RL.length),'long,',n,'sections, bed',round(bed[0],1),round(bed[-1],1),'under the bridge',[round(min(r[6],r[8])-r[2],1) for r in riv if r[10]&12])
# main bridge
bi=main.intersection(RL);t=main.project(bi);a,b=main.interpolate(t-24),main.interpolate(t+24);mbr=[round(a.x,2),round(a.y,2),round(H(a.x,a.y)+.06,2),round(b.x,2),round(b.y,2),round(H(b.x,b.y)+.06,2)]
RW=RL.buffer(30);RP=unary_union(rp)
# pond, playground, paths
def blob(x,z,rx,rz,j,n=11):
    p=[(x+rx*(1+random.uniform(-j,j))*math.cos(t),z+rz*(1+random.uniform(-j,j))*math.sin(t)) for t in np.linspace(0,6.283,n,endpoint=False)];return Polygon(spl(p+[p[0]],80)).buffer(0)
pond=blob(-1905,2404,56,40,.16)
hs=[gy(x,z) for x,z in pond.exterior.coords];lvl=round(min(hs)-.7,2);strips=[]
z=pond.bounds[1]+2
while z<pond.bounds[3]:
    q=pond.intersection(LineString([(-2100,z),(-1700,z)]))
    for g in getattr(q,'geoms',[q]):
        if g.length>4: strips.append([round(g.bounds[0],1),round(g.bounds[2],1),round(z,1)])
    z+=4
print('pond level',lvl,'rim',round(min(hs),1),round(max(hs),1),len(strips))
stones=[[round(p.x,1),round(p.y,1),round(random.uniform(3,7),1)] for p in [pond.exterior.interpolate(t) for t in np.arange(0,pond.exterior.length,9)]]
isle=[-1911,2400]
P2=lambda *q:spl([p if p[0]<-1000 else M(*p) for p in q],70)
raw=[P2((-2082,2300),(-2040,2318),(-1990,2330),(-1972,2380),(-1965,2440),(-1900,2476),(-1830,2468),(-1770,2440)),P2((-1951,2266),(-1956,2300),(-1968,2340)),P2((-1968,2345),(-1900,2340),(-1838,2362),(-1822,2410),(-1838,2466)),P2((-1965,2440),(-1978,2500),(-1976,2590)),P2((-1842,2470),(-1862,2510),(-1880,2590)),P2((-1908,2904),(-1860,2880),(-1810,2925),(-1758,2915)),P2((-1840,2900),(-1846,2960),(-1810,3040))]
NO=unary_union([EX.buffer(4),AS_.buffer(1.5),RL.buffer(21),RP.buffer(1),pond.buffer(3),LP['pitch'].buffer(3),LP['play']])
paths=[]
for q in raw:
    l=LineString(q).difference(NO)
    for g in getattr(l,'geoms',[l]):
        if g.length>14:
            k=max(1,round(g.length/9));paths.append([[round(p.x,1),round(p.y,1)] for p in [g.interpolate(i/k,normalized=True) for i in range(k+1)]])
PU=unary_union([LineString(p).buffer(4) for p in paths]);play=box(-1892,2512,-1840,2552);
# things
used=unary_union([EX.buffer(14),AS_.buffer(9),LU.buffer(6),RL.buffer(27),RP.buffer(5),pond.buffer(4),PU.buffer(3),play.buffer(4)]);up_=prep(used)
trees=[]
def tree(x,z,k,s,gap):
    if up_.contains(Point(x,z)) or any(math.hypot(x-t[0],z-t[1])<gap for t in trees): return
    trees.append([round(x,1),round(z,1),k,round(s,2)])
for _ in range(1400):
    if len(trees)>=62: break
    tree(random.uniform(-2085,-1755),random.uniform(2235,2585),random.choice([1,1,1,2,3]),random.uniform(.6,.95),17)
n0=len(trees)
for i in range(0,int(RL.length),19):
    p=RL.interpolate(i);a=RL.interpolate(i+1)
    for s in(1,): 
        x,z=p.x-(a.y-p.y)*31*s,p.y+(a.x-p.x)*31*s
        if random.random()<.75: tree(x+random.uniform(-3,3),z+random.uniform(-2,5),3 if random.random()<.45 else 1,random.uniform(.5,.75),13)
n1_=len(trees)
for _ in range(700):
    if len(trees)>=n1_+24: break
    tree(random.uniform(-1905,-1760),random.uniform(2865,3080),random.choice([1,2,1]),random.uniform(.6,.9),17)
for _ in range(500):
    if len(trees)>=n1_+46: break
    tree(random.uniform(-2352,-2334),random.uniform(1200,2580),random.choice([1,1,4]),random.uniform(.55,.9),24)
for x,z in((-1375,2975),(-1360,2990),(-1425,3022),(-1440,3032),(-1378,3030),(-1345,3000)): tree(x,z,1,.7,10)
lamps=[]
for s in streets:
    if s['c']!=0: continue
    g=poly[s['id']][1];k=0
    for d_ in np.arange(30,g.length-20,92):
        p,a=g.interpolate(d_),g.interpolate(d_+1);sd=1 if (k%2 and 'river' not in s['id']) else -1;k+=1
        nx,nz=-(a.y-p.y)*sd,(a.x-p.x)*sd;x,z=p.x+nx*(s['w']/2+4.5),p.y+nz*(s['w']/2+4.5)
        if 'river' in s['id'] and RL.distance(Point(x,z))<30: nx,nz=-nx,-nz;x,z=p.x+nx*(s['w']/2+4.5),p.y+nz*(s['w']/2+4.5)
        if unary_union([EX.buffer(2),LU]).contains(Point(x,z)) or any(q.contains(Point(x,z)) for q in AS.values()): continue
        lamps.append([round(x,1),round(z,1),round(-nx,3),round(-nz,3)])
plamps=[]
for p in paths:
    g=LineString(p)
    for d_ in np.arange(16,g.length,62):
        q,a=g.interpolate(d_),g.interpolate(min(d_+1,g.length));plamps.append([round(q.x-(a.y-q.y)*6,1),round(q.y+(a.x-q.x)*6,1)])
bench=[]
for p in paths:
    g=LineString(p)
    for d_ in np.arange(38,g.length-6,78):
        q,a=g.interpolate(d_),g.interpolate(d_+1);nx,nz=-(a.y-q.y),(a.x-q.x);bench.append([round(q.x+nx*6.5,1),round(q.y+nz*6.5,1),round(-nx,3),round(-nz,3)])
# markings on the lots: bay rows [x, z, count, step x], both ends open
rows=[[-1560,2726,15],[-1560,2772,15],[-1560,2818,15],[-1560,2864,15],[-1560,2910,13],[-1560,2962,11]];bays=[];lines=[]
def ln2(x1,z1,x2,z2,w=.5): lines.append([x1,z1,round(TY(x1,z1)+.04,3),x2,z2,round(TY(x2,z2)+.04,3),w])
for x,z,n_ in rows:
    for i in range(n_+1):
        X=x+i*12.5
        if LP['meet'].contains(box(X-1,z-10,X+1,z+10)): bays.append([round(X,1),z,round(TY(X,z-10)+.03,3),round(TY(X,z+10)+.03,3)])
for z in(2788,2828,2900):
    for i in range(5): bays.append([round(-2077+i*12.5,1),z,round(TY(-2077+i*12.5,z-10)+.03,3),round(TY(-2077+i*12.5,z+10)+.03,3)])
chk=[]
for x in(-2081,-2003):
    for a,b in((2439,2494),(2494,2549)): ln2(x,a,x,b)
for z in(2439,2494,2549):
    for a,b in((-2081,-2042),(-2042,-2003)): ln2(a,z,b,z)
for z,e in((2439,1),(2549,-1)):
    ln2(-2057,z+e*14,-2027,z+e*14)
    for x in(-2057,-2027): ln2(x,z,x,z+e*14)
goals=[[-2042,2437,round(TY(-2042,2437),2),1],[-2042,2551,round(TY(-2042,2551),2),-1]]
masts=[[-1690,2706,225],[-1358,2706,135],[-1358,2944,45],[-1690,3028,315],[-1530,2840,0],[-2178,2126,90],[-2178,2500,90]]
for z in(1978,2478):
    for i in range(10):
        for j in(0,1): chk.append([round(sx-24.3+i*5.4,2),z+j*5,(i+j)%2])
py=[TY(-2042,2494)]
D_=dict(regions=[[-2372,1152,-2152,2392],[-2372,2392,-2152,2592],[-2152,1152,-1824,1496],[-1824,1152,-1496,1496],[-2152,1496,-1824,1840],[-1824,1496,-1496,1840],[-2152,1840,-1824,2184],[-1824,1840,-1496,2184],[-2152,2184,-1824,2624],[-1824,2184,-1496,2624],[-2104,2624,-1720,3112],[-1720,2624,-1336,3112]],
 streets=streets,tiles=tiles,river=riv,bridge=mbr,foot=foot,ramps=ramps,pond=dict(y=lvl,strips=strips,stones=stones,isle=isle),paths=paths,trees=trees,lamps=lamps,plamps=plamps,bench=bench,bays=bays,check=chk,lines=lines,goals=goals,masts=masts,strip=sx,sq=0)
json.dump(D_,open(D+'nishi_ground.json','w'),separators=(',',':'));print('trees',len(trees),'lamps',len(lamps),len(plamps),'bench',len(bench),'tiles',len(tiles),'bays',len(bays),'paths',len(paths));import os;print(os.path.getsize(D+'nishi_ground.json'))
import pickle;pickle.dump(dict(AS=AS,EX=EX,LU=LU,LP=LP,RL=RL,RP=RP,pond=pond,PU=PU,HG=HG),open('ng.pkl','wb'))
import cv2
Sc=.9;im=np.full((int(2000*Sc),int(1080*Sc),3),(96,140,110),np.uint8)
def dr(g,c):
    for q in getattr(g,'geoms',[g]):
        if q.geom_type=='Polygon':cv2.fillPoly(im,[((np.array(r.coords)-[-2400,1140])*Sc).astype(int) for r in [q.exterior]+list(q.interiors)],c)
dr(EX,(70,66,62));dr(LU,(120,124,130));dr(RL.buffer(17),(150,120,60));dr(RP,(170,170,170))
for i,(n,a) in enumerate(AS.items()): dr(a,(80+20*(i%4),90,110+20*(i%3)));p=poly[n][1].interpolate(.5,normalized=True);cv2.putText(im,n[6:],(int((p.x+2400)*Sc)-20,int((p.y-1140)*Sc)),0,.38,(255,255,255),1)
for f in fb: dr(f,(60,90,180))
dr(pond,(170,140,60));dr(PU,(150,200,215));dr(play,(120,180,210))
for t in trees: cv2.circle(im,(int((t[0]+2400)*Sc),int((t[1]-1140)*Sc)),6,(40,100+20*t[2],40),-1)
for t in lamps+plamps: cv2.circle(im,(int((t[0]+2400)*Sc),int((t[1]-1140)*Sc)),2,(0,220,255),-1)
for s in streets:
    for k in(0,1):
        if s['e'][k]: p=s['p'][-k];cv2.circle(im,(int((p[0]+2400)*Sc),int((p[1]-1140)*Sc)),4,(0,0,255),-1)
cv2.imwrite('/tmp/g.png',im)

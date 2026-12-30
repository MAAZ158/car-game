import sys;sys.path.insert(0,'/home/claude/kita')
from kbase import *
import pickle
from shapely.geometry import Point
G={r['id']:r for r in R}
def rl(i): return LineString([(p[0],p[-1]) for p in G[i]['points']])
def on(i,x,z):                      # nearest point of an existing road: x, z, height
    P=np.array([[p[0],p[1],p[-1]] for p in G[i]['points']]);k=int(np.argmin(np.hypot(P[:,0]-x,P[:,2]-z)));return (P[k,0],P[k,2],P[k,1])
B='bamboo_lane'
# nodes inside the web: x, z
N=dict(a0=(-720,-1955),a1=(-470,-1925),a2=(-150,-1945),a3=(190,-1965),a4=(500,-1930),a5=(850,-1915),a6=(1120,-1895),
 p3=(545,-2208),p4=(-430,-1722),
 b0=(-740,-1795),b1=(-400,-1800),b2=(-40,-1790),b3=(330,-1810),b4=(620,-1785),b5=(960,-1770),
 c0=(-640,-2330),c1=(-330,-2375),c2=(40,-2345),c3=(400,-2315),c4=(790,-2285),c5=(1080,-2325),
 d0=(-560,-2480),d1=(-180,-2490),d2=(230,-2475),d3=(560,-2455),d4=(960,-2430))
J=dict(mW=on('market_st',-960,-2360),mS=on('market_st',-985,-1900),mN=on('market_st',-960,-2520),kE=on('kg_000',1386,-1915),kN=on('kg_000',1386,-2348),
 l0=on(B,-560,-2100),l1=on(B,-20,-2180),l2=on(B,450,-2150),l3=on(B,1010,-2020),u0=on(B,-760,-2100),u1=on(B,-130,-2170),u2=on(B,235,-2200),u3=on(B,900,-1990),u4=on(B,1190,-2130),
 k4=on('kn_1',-415,-1640),k0=on('kn_1',-560,-1640),k1=on('kn_1',130,-1640),k2=on('kn_1',800,-1690),k3=on('kn_1',1080,-1680))
from shapely.geometry import Point
W=[ # id, width, nodes and free points between
 ('take_1',32,['mS',(-860,-1925),'a0',(-600,-1950),'a1',(-330,-1900),(-240,-1910),'a2',(20,-1985),'a3',(340,-1965),'a4',(660,-1895),'a5',(1000,-1925),'a6',(1260,-1915),'kE']),
 ('take_2',28,['b0',(-570,-1835),'b1',(-210,-1765),'b2',(150,-1835),'b3',(470,-1770),'b4',(800,-1810),'b5']),
 ('take_3',28,['l0',(-590,-2045),(-660,-2000),'a0',(-790,-1880),'b0',(-700,-1735),(-600,-1690),'k0']),
 ('take_4',28,['a1',(-500,-1860),'b1']),
 ('take_5',28,['l1',(-90,-2110),(-60,-2030),'a2',(-130,-1860),'b2',(60,-1730),(110,-1690),'k1']),
 ('take_6',28,['l2',(370,-2080),(230,-2040),'a3',(250,-1880),'b3']),
 ('take_7',28,['a4',(560,-1860),'b4']),
 ('take_8',28,['l3',(930,-1970),'a5',(900,-1840),'b5',(1050,-1735),'k3']),
 ('take_9',28,['b4',(700,-1740),'k2']),
 ('ue_1',32,['mW',(-810,-2370),'c0',(-480,-2375),'c1',(-140,-2345),'c2',(220,-2355),'c3',(600,-2275),'c4',(950,-2335),'c5',(1230,-2320),'kN']),
 ('ue_2',28,['mN',(-760,-2475),'d0',(-370,-2510),'d1',(20,-2460),'d2',(400,-2490),'d3',(760,-2420),'d4',(1060,-2395),'c5']),
 ('ue_3',28,['u0',(-800,-2190),(-740,-2270),'c0',(-560,-2405),'d0']),
 ('ue_4',28,['u1',(-190,-2240),(-280,-2300),'c1',(-300,-2460),'d1']),
 ('ue_5',28,['u2',(230,-2250),(110,-2300),'c2',(100,-2440),'d2']),
 ('ue_6',28,['c3',(490,-2370),(530,-2410),'d3']),
 ('ue_7',28,['u3',(960,-2080),(900,-2180),(820,-2235),'c4',(850,-2360),'d4']),
 ('meet',24,['c3',(455,-2275),(490,-2238),'p3']),
 ('stall',24,['p4',(-420,-1690),'k4']),
 ('ue_8',28,['u4',(1160,-2230),(1110,-2270),'c5']),
]
def curve(P):
    P=np.array(P,float);d=np.r_[0,np.cumsum(np.sqrt(np.hypot(*np.diff(P,axis=0).T)))]
    from scipy.interpolate import CubicSpline
    cs=CubicSpline(d,P,bc_type='natural');q=cs(np.linspace(0,d[-1],1500));s=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))];n=max(4,round(s[-1]/8));t=np.linspace(0,s[-1],n+1);return np.c_[np.interp(t,s,q[:,0]),np.interp(t,s,q[:,1])]
C2={}
for i,w,L in W: C2[i]=curve([J[q][:2] if q in J else N[q] if isinstance(q,str) else q for q in L])
# heights: one system over all lanes: near the ground, smooth, at most GR steep; nodes shared; mouths fixed at the road's height
GR=.12;idx={};pts=[];fix={}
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
lid=np.concatenate([[k]*len(i) for k,i in enumerate(seg)]);pr=[(a,b) for a,b in cKDTree(pts).query_pairs(38) if lid[a]!=lid[b]]
pa=np.array([p[0] for p in pr]);pb=np.array([p[1] for p in pr]);pl=np.maximum(np.hypot(*(pts[pa]-pts[pb]).T)*.8,2)
Ea,Eb,El=np.r_[ea,pa],np.r_[eb,pb],np.r_[el,pl];cnt=np.zeros(len(h));np.add.at(cnt,Ea,1);np.add.at(cnt,Eb,1);wa,wb=.9/np.maximum(2,cnt[Ea]),.9/np.maximum(2,cnt[Eb])
EXR=[(LineString([(q[0],q[-1]) for q in r['points']]),r['width'],np.array([[q[0],q[-1],q[1]] for q in r['points']])) for r in R if r['id'] in ('market_st','bamboo_lane','kn_1','kg_000','kgc_kn_1','kgc_bamboo_lane')]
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
        d=h[Eb]-h[Ea];ex=np.sign(d)*np.maximum(abs(d)-GR*El,0);mv=np.zeros_like(h);np.add.at(mv,Ea,ex*wa);np.add.at(mv,Eb,-ex*wb);h+=mv;tie()
out=[]
for (i,w,L),ids in zip(W,seg):
    q=pts[ids];y=h[ids];s=np.hypot(*np.diff(q,axis=0).T);gr=abs(np.diff(y))/s
    v=np.diff(q,axis=0);an=np.unwrap(np.arctan2(v[:,1],v[:,0]));k=abs(np.diff(an))/8;rad=1/max(k.max(),1e-6);off=y-g[ids]
    print(f'{i:7s} w{w} len {s.sum():5.0f} steepest {gr.max()*100:4.1f}% radius {rad:4.0f}  fill {off.max():4.1f} cut {off.min():5.1f}');out.append((i,w,np.c_[q[:,0],y,q[:,1]]))
print('total',sum(np.hypot(*np.diff(C2[i],axis=0).T).sum() for i,_,_ in W))
pickle.dump((out,N,J,nid),open('/home/claude/bam/plan.pkl','wb'))
ls={i:LineString(q[:,[0,2]]) for i,w,q in out};ks=list(ls)
# clashes that are not nodes
for a in range(len(ks)):
    for b in range(a+1,len(ks)):
        x=ls[ks[a]].intersection(ls[ks[b]])
        for p in getattr(x,'geoms',[x]):
            if not p.is_empty and p.geom_type=='Point' and min(np.hypot(p.x-n[0],p.y-n[1]) for n in N.values())>25: print('cross',ks[a],ks[b],round(p.x),round(p.y))
D03=Point(-294.9,-2048).buffer(95)
for i in ks:
    if ls[i].distance(Point(-294.9,-2048))<100: print('near D03',i,ls[i].distance(Point(-294.9,-2048)))

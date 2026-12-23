# v5.6: gentler path in front of the pagoda, street lamps / lantern strings / vending machines for the whole district, building areas
from kirigaoka_geo import *
import shapely
from collections import Counter,defaultdict
N=json.load(open('/home/claude/car-game/Assets/City/Map/Data/kirigaoka_buildings.json'));assert N['version']=='v5.5'
src=open('kirigaoka_courts_fix.py').read();CT={c['middle']:c for c in N['courts']}
s0=open('kirigaoka_courts.py').read();exec(s0[s0.index("def foot("):s0.index("def big(")])
exec(src[src.index("LEN={1"):src.index("# pagoda terrace")].replace("CT={c['middle']:c for c in N['courts']};",""));exec(src[src.index("seg=lambda"):src.index("# M001: the ring")].replace("'on temple steps'","'on steps'"))
# 1. M011: one smooth curve from the western way in to the hall
t=[t for t in N['terraces'] if t['id']=='T5'][0];x=t['x']-t['w']/2;n=0
while t['y']-(n+1)>Y(x-1.6*(n+.5),t['z'])-.17+.3: n+=1
t['steps']=0;t['west']=[t['z'],16,n];print('pagoda steps on the west side',n)
c=CT['M011'];g=[b for b in c['beds'] if b[0]<2640 and b[1]<-2290][0];cx,cz,f=g[0]-4,g[1],13/17   # smaller cherry bed, clear of the steps
for k,i in(('trees',1),('rocks',0),('bushes',0)):
    for v in c[k]:
        if np.hypot(v[i]-g[0],v[i+1]-g[1])<17: v[i],v[i+1]=round(cx+(v[i]-g[0])*f,3),round(cz+(v[i+1]-g[1])*f,3)
g[:]=[round(cx,3),cz,13]
W=walls(c);ob=unary_union([foot(t) for t in N['terraces'] if t['middle']=='M011']+[box(t['x']-t['w']/2-1.6*n-1,t['z']-9,t['x'],t['z']+9)])
bl=unary_union([HU,WU,W,ob]+[Point(q[:2]).buffer(q[2]+1.2) for q in c['beds']]+[box(q[0]-q[2]/2-1,q[1]-q[3]/2-1,q[0]+q[2]/2+1,q[1]+q[3]/2+1) for q in c['zen']])
way=LineString([(2556,-2262),(2579,-2272),(2610,-2270),(2650,-2262),(2693,-2262),(2741.6,-2273.4),(2767,-2273.4)]);n=int(way.length/4);p=np.array([way.interpolate(i/n,normalized=True).coords[0] for i in range(n+1)]);R0=11
def push(q):
    P=Point(q);d=bl.distance(P)
    if d>=R0: return q
    a=np.array(shapely.ops.nearest_points(bl,P)[0].coords[0]) if hasattr(shapely,'ops') else q;v=q-a;l=np.hypot(*v)
    return q if l<1e-6 else a+v/l*min(R0,l+.6)
import shapely.ops
for k in range(6000):
    q=p.copy();L=p[:-2]*0
    # bending force: 4th difference, keeps the curve as gentle as the free space allows
    d4=np.zeros_like(p);d4[2:-2]=p[:-4]-4*p[1:-3]+6*p[2:-2]-4*p[3:-1]+p[4:]
    d2=np.zeros_like(p);d2[1:-1]=p[:-2]-2*p[1:-1]+p[2:]
    q-=.06*d4;q+=.01*d2;q[:2]=p[:2];q[-3:]=p[-3:]
    if k%4==0: q[2:-3]=[push(v) for v in q[2:-3]]
    p=q
l=LineString(p);e=np.diff(p,axis=0);a=np.unwrap(np.arctan2(e[:,1],e[:,0]));kap=np.abs(np.convolve(np.diff(a),np.ones(3)/3,'same'))/np.hypot(*e[1:].T);print('tightest radius',round(1/kap[2:-2].max()),'clear each side',round(l.distance(bl),1),'to walls',round(l.distance(W),1),'at x',[round(v) for v in p[2:-2][np.argsort(-kap[2:-2])[:3]][:,0]])
o=[[2607.02,-2275.99],[2650,-2251],[2672,-2254.5],[2693,-2263],[2741.6,-2273.4],[2579.02,-2275.99],[2556,-2262],[2741.6,-2273.4]];isold=lambda v:any(np.hypot(v[0]-a[0],v[1]-a[1])<.1 for a in o)
P=[v for v in c['paths'] if not(isold(v[:2]) and isold(v[2:4]) and v[2]<2745) and not(v[0]==2646)]
J=[j for j in c['joints'] if not(isold(j[:2]) and j[0]<2740)];r=[np.array(v) for v in l.simplify(.45).coords];wd=20
for i in range(len(r)-1):
    if r[i][0]<2745: P.append([*r[i],*r[i+1],wd,.11 if i%2 else .09]); 
    if i: J.append([*r[i],wd/2])
r2=finish('M011',P,J)
for mid,bad in (('M011',(2803,-2275)),('M001',(2535,-1976))): 
    L=CT[mid]['lamps'];k=[v for v in L if np.hypot(v[0]-bad[0],v[1]-bad[1])<13];CT[mid]['lamps']=[v for v in L if v not in k];print(mid,'bend lamps removed',k)
CT['M011']['edges']=[v for v in CT['M011']['edges'] if min(np.hypot(v[k]-2880,v[k+1]+2357) for k in(0,2))>17]
# 2. street furniture
S={r['id']:(LineString(r['pts']),r['w']) for r in K['roads']};by=defaultdict(list)
for b in N['buildings']: by[b[8]].append(b)
HT=shapely.STRtree([p for _,p in HB]);lane=unary_union([LineString(m['lane']).buffer(16) for m in N['middles'] if m['lane']]);GW=unary_union([LineString([w[:2],w[2:4]]).buffer(1) for w in N['walls']]);cw=unary_union([walls(c) for c in N['courts']]+[LineString([p[:2],p[2:4]]).buffer(p[4]/2+2) for c in N['courts'] for p in c['paths']])
no=unary_union([lane,PU.buffer(8),cw]);[shapely.prepare(g) for g in(no,GW,HU)];RT={k:unary_union([v.buffer(w/2+7) for q,(v,w) in S.items() if q!=k and v.distance(S[k][0])<60]) for k in by}
def door(pt,k):
    v=99
    for i in HT.query(Point(pt).buffer(40)):
        q=HB[i][0]
        f=np.array(q[4:6]);r=np.array([-f[1],f[0]]);u=np.array(pt)-np.array(q[2:4])
        if 0<u@f<N['kit'][q[1]][1]/2+9: v=min(v,abs(u@r))
    return v
def ok(pt,k,m=.4):
    P=Point(pt);return not no.contains(P) and not RT[k].contains(P) and HU.distance(P)>m and GW.distance(P)>.6
def frame(l,s): a=np.array(l.interpolate(s).coords[0]);e=np.array(l.interpolate(min(s+1,l.length)).coords[0])-np.array(l.interpolate(min(s+1,l.length)-1).coords[0]);e/=np.hypot(*e);return a,e,np.array([-e[1],e[0]])
near=lambda a:len([i for i in HT.query(Point(a).buffer(46)) if HB[i][1].distance(Point(a))<46])
rd=lambda v:[round(float(x),3) for x in v]
for k,b in by.items():
    if k=='kg_014' or len(b)<8: continue
    l,w=S[k];main=k in('kg_000','kg_012');la=[];side=1
    for s in np.arange(24,l.length-16,66):
        c=[]
        for o in range(-14,15,2):
            a,e,n_=frame(l,s+o)
            for sd in(1,-1):
                q=a+n_*sd*(w/2+1.5)
                if ok(q,k,1) and near(a)>=2 and door(q,k)>5: c.append((abs(o)+(0 if sd==side else 20),tuple(rd((*q,*(-n_*sd))))))
        if c: la.append(list(min(c)[1]));side=-side
    if la: N['lamps'][k]=la
    if main:
        st=[]
        for s in np.arange(40,l.length-20,70):
            c=[]
            for o in range(-24,25,2):
                a,e,n_=frame(l,s+o);q=[a+n_*i*(w/2+3) for i in(-1,1)]
                if near(a)>=4 and all(ok(v,k,.25) and door(v,k)>5 for v in q) and all(np.hypot(*(np.array(v[:2])-x[:2]))>3.5 for v in la for x in q) and all(np.hypot(*(a-np.array(t[:2])))>50 for t in st): c.append((abs(o),rd((*a,*e))+[w]))
            if c: st.append(min(c)[1])
        N['lanterns'][k]=st
    if len(b)>=16:
        gw=sorted([w for w in N['walls'] if w[4]==k and np.hypot(w[0]-w[2],w[1]-w[3])>7],key=lambda w:-np.hypot(w[0]-w[2],w[1]-w[3]));v=[]
        for g in gw:
            a=np.array([(g[0]+g[2])/2,(g[1]+g[3])/2]);q=np.array(l.interpolate(l.project(Point(a))).coords[0]);nn=np.array([-(g[3]-g[1]),g[2]-g[0]]);nn=nn/np.hypot(*nn);nn=nn if nn@(q-a)>0 else -nn;c=a+nn*1.95
            if len(v)<(3 if main else 1) and nn@(q-a)/max(np.hypot(*(q-a)),.1)>.9 and Point(c).buffer(2).distance(l)>w/2-.5 and not no.contains(Point(c)) and HU.distance(Point(c))>2.2 and min([np.hypot(*(c-np.array(t[:2]))) for t in la] or [99])>5: v.append(rd((*c,*nn)))
        if v: N['vending'][k]=v
print({k:(sum(len(v) for v in N[k].values()),len(N[k])) for k in('lamps','lanterns','vending')},{k:len(v) for k,v in N['lanterns'].items()})
# 3. areas by position (x): the script builds the ones listed in AREAS
N['areas']=dict(A=[2150,2950],B=[0,2150],C=[2950,9000])
for m in N['middles']: g=MID[m['id']];m['x'],m['z']=round(g.centroid.x,1),round(g.centroid.y,1)
TRI=dict(Kiri_Shop=1627,Kiri_RowHouse=1160,Kiri_CornerStore=1294,Kiri_OldHouse=1347,Kiri_ModernHouse=809,Kiri_Apartment=1600,Kiri_Storehouse=512,Kiri_PlayerHome=0)
for a,(u,v) in N['areas'].items():
    b=[q for q in N['buildings'] if u<=q[2]<v and q[1]!='Kiri_PlayerHome'];print(a,'buildings',len(b),'already',sum(q[8]=='kg_014' for q in b),'tris',sum(TRI[q[1]] for q in b),'walls',sum(u<=w[0]<v for w in N['walls']),'middles',sum(u<=m['x']<v for m in N['middles']),'lamps',sum(u<=q[0]<v for k in N['lamps'].values() for q in k))
N['version']='v5.6';json.dump(N,open('kirigaoka_buildings.json','w'),separators=(',',':'))

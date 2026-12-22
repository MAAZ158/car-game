import json,random,numpy as np
from shapely.geometry import Polygon,Point,LineString,MultiPolygon
from shapely.ops import unary_union,substring
from shapely import affinity
from shapely.strtree import STRtree
from collections import Counter
random.seed(5)
O='/home/claude/mapgen/out/';K=json.load(open(O+'kirigaoka.json'));M=json.load(open(O+'markers.json'))
pl=K['plane'];pn=lambda x,z:pl['gx']*(x-pl['x0'])+pl['gz']*(z-pl['z0'])+pl['y']
streets={r['id']:(LineString(r['pts']),r['w'],r['name']) for r in K['roads']}
tri=lambda m:unary_union([Polygon([(t[0],t[1]),(t[2],t[3]),(t[4],t[5])]).buffer(.06) for o in K['overlays'] if o['mat']==m for t in o['tris']])
paved=unary_union([l.buffer(w/2) for l,w,_ in streets.values()]+[tri('Street')]).buffer(.4).buffer(-.4)
park=tri('Grass');temple=tri('Cobblestone');loop=Polygon(streets['kg_000'][0].coords)
def rect(c,f,w,d): r=np.array([-f[1],f[0]]);return Polygon([c+r*a*w/2+f*b*d/2 for a,b in((-1,-1),(1,-1),(1,1),(-1,1))])
lots=[]
for p in M['dealership_plots']:
    c=np.array([p['pos'][0],p['pos'][2]])
    if loop.contains(Point(c)): f=np.array([p['look'][0],p['look'][2]]);lots.append(rect(c+f*9,f,114,142))
lots=unary_union(lots)
homes=[(s['pos'][0],s['pos'][2]) for s in M['spawns'] if s['area'] in('R2','R3')]
# width, depth, height. Same footprints as the building handover (Kiri_* models)
KIT={'shophouse':(20,30,23),'machiya':(20,34,22),'oldhouse':(30,30,20),'modern':(24,28,29),'corner':(28,28,22),'apartment':(46,32,33),'kura':(18,24,20),'home':(34,30,0)}
MIX={'machiya':.27,'shophouse':.23,'oldhouse':.15,'modern':.17,'kura':.06,'apartment':.06,'corner':.06}
SET=3.5   # front line: every building starts exactly this far from the street edge
placed=[];polys=[];walls=[];gates=[]
polys_t=[]
def hits(P,gap=.75):
    b=P.bounds
    return any(bb[0]<b[2]+gap and bb[2]>b[0]-gap and bb[1]<b[3]+gap and bb[3]>b[1]-gap and q.distance(P)<gap for q,bb in polys)
def put(t,c,f,b):
    w,d,h=KIT[t];P=rect(c,f,w,d);polys.append((P,P.bounds));ys=[pn(*q) for q in list(P.exterior.coords)[:4]]
    placed.append(dict(t=t,x=round(float(c[0]),2),z=round(float(c[1]),2),fx=round(float(f[0]),4),fz=round(float(f[1]),4),y=round(max(ys),2),drop=round(max(ys)-min(ys),2),b=b,v=random.randrange(6)))
raw=loop.buffer(-14).difference(paved).difference(park.buffer(1.5)).buffer(-1.5).buffer(1.5)
blocks=sorted([g for g in raw.geoms if g.area>500],key=lambda g:-g.area)
inner=[];info=[]
for bi,B in enumerate(blocks):
    if B.intersection(lots).area>.75*B.area: continue
    line=B.buffer(-SET,join_style='mitre',mitre_limit=2)
    comps=[g for g in (line.geoms if hasattr(line,'geoms') else [line]) if g.area>250]
    for F in comps:
        R=LineString(F.exterior.simplify(.8).coords);L=R.length
        # which part of the outline faces a street (not the park)
        street=lambda p:paved.distance(p)<SET+3.0
        rowed=F.buffer(-20).area>0
        big=F.buffer(-52).area
        # drive-in openings into big middles: two, on different sides, away from corners
        ga=[]
        if big>5200:
            cand=[]
            for s in np.arange(0,L,6):
                a=np.array(R.interpolate(s).coords[0]);e=np.array(R.interpolate((s+2)%L).coords[0])-a;a0=np.array(R.interpolate((s-45)%L).coords[0]);a1=np.array(R.interpolate((s+45)%L).coords[0])
                if np.hypot(*e)<1.5: continue
                e/=np.hypot(*e);st=np.hypot(*(a1-a0))
                if st<87 or not street(Point(a)) or lots.distance(Point(a))<30: continue
                n=np.array([-e[1],e[0]]);n=n if F.contains(Point(a+n*3)) else -n
                if F.buffer(-52).distance(Point(a+n*52))>14: continue
                cand.append((s,a,n))
            best=None
            for i,x in enumerate(cand):
                for y in cand[i+1:]:
                    d=np.hypot(*(x[1]-y[1]));sc=d-(60 if x[2]@y[2]>.3 else 0)
                    if best is None or sc>best[0]: best=(sc,x,y)
            if best: ga=[best[1],best[2]]
        gp=[]
        for s,a,n in ga:
            P=rect(a+n*(26-SET),-n,26,60);gp.append(P);polys.append((P,P.bounds));gates.append(dict(x=float(a[0]),z=float(a[1]),nx=float(n[0]),nz=float(n[1]),b=bi))
        zone=F.buffer(.6);busy=lots
        # temple grounds keep one clear approach from the street
        tp=temple.intersection(F)
        if tp.area>3000:
            c0=np.array(tp.representative_point().coords[0]);s=R.project(Point(c0));a=np.array(R.interpolate(s).coords[0]);n=(c0-a)/max(np.hypot(*(c0-a)),1);P=rect(a+n*30,-n,30,72);polys.append((P,P.bounds));gates.append(dict(x=float(a[0]),z=float(a[1]),nx=float(n[0]),nz=float(n[1]),b=bi,temple=1))
        last=[];n0=len(placed)
        def fit(t,s,deep=8):
            w,d,_=KIT[t]
            if s+w>L+w*.5: return None
            a=np.array(R.interpolate(s%L).coords[0]);b=np.array(R.interpolate((s+w)%L).coords[0]);e=b-a;l=np.hypot(*e)
            if l<w*.93: return None
            e/=l;n=np.array([-e[1],e[0]]);m=(a+b)/2;n=n if F.contains(Point(m+n*2)) else -n
            if not street(Point(m)): return None
            # push back until the front line clears the street line everywhere
            for k in range(0,deep):
                c=m+n*(d/2+.05+k*.5);P=rect(c,-n,w,d)
                if zone.contains(P): break
            else: return None
            if P.intersects(busy) or hits(P): return None
            if t=='kura' and any(h['t']=='kura' and (h['x']-c[0])**2+(h['z']-c[1])**2<130**2 for h in placed): return None
            if t=='corner' and any(h['t']=='corner' and (h['x']-c[0])**2+(h['z']-c[1])**2<75**2 for h in placed): return None
            return c,-n
        # player homes: an open parking lot in the row
        for hx,hz in homes:
            if F.buffer(8).contains(Point(hx,hz)):
                s0=R.project(Point(hx,hz))
                for ds in range(0,26):
                    done=False
                    for sg in(1,-1):
                        r=fit('home',s0-17+ds*sg)
                        if r: put('home',*r,bi);done=True;break
                    if done: break
        # corners first: a corner building on each side of every real corner, then the rows between them
        V=np.array(R.coords)[:-1];cs=[]
        for s in np.arange(0,L,3):
            a,b,c=[np.array(R.interpolate((s+k)%L).coords[0]) for k in(-16,0,16)];u,v=b-a,c-b
            if np.hypot(*u)>1 and np.hypot(*v)>1:
                t=np.degrees(np.arccos(np.clip(u@v/np.hypot(*u)/np.hypot(*v),-1,1)))
                if t>50: cs.append((t,s))
        cs.sort(reverse=True);ck=[]
        for t,s in cs:
            if all(min(abs(s-q),L-abs(s-q))>30 for q in ck): ck.append(s)
        for i,s in enumerate(sorted(ck)):
            o=['corner','shophouse','modern','machiya','kura'] if i%2==0 else ['shophouse','corner','modern','machiya','kura']
            for t in o:
                ok=False
                for ds in range(0,30):
                    r=fit(t,s+ds)
                    if r: put(t,*r,bi);ok=True;break
                if ok: break
        s=0.0
        while s<L:
            o=sorted(MIX,key=lambda t:-random.random()**(1/MIX[t]));o=[t for t in o if t not in last]+[t for t in last]
            o=[t for t in o if t!='kura']+['kura'] if random.random()<.8 else o
            for t in o:
                r=fit(t,s)
                if r: put(t,*r,bi);last=(last+[t])[-2:];s+=KIT[t][0]+.9;break
            else: s+=1.0
        # second pass: anything that still fits in a gap
        for s in np.arange(0,L,1.0):
            for t in ('oldhouse','modern','machiya','shophouse','kura'):
                r=fit(t,s,16)
                if r: put(t,*r,bi);break
        inner.append((bi,F,gp))
A=[q for q,_ in polys[:]];H=[rect(np.array([h['x'],h['z']]),np.array([h['fx'],h['fz']]),*KIT[h['t']][:2]) for h in placed];T=STRtree(H)
HU=unary_union(H)
# garden walls close what is left of each street line
wl=0
for bi,F,gp in inner:
    R=LineString(F.exterior.simplify(.8).coords);opn=unary_union([HU.buffer(1.2),lots]+[P.buffer(.5) for P,_ in polys if P not in H and P.intersects(F)] if False else [HU.buffer(1.2),lots]+[Point(g['x'],g['z']).buffer(15 if g.get('temple') else 13) for g in gates if g['b']==bi])
    rest=R.difference(opn)
    for g in (rest.geoms if hasattr(rest,'geoms') else [rest]):
        if g.is_empty or g.length<3: continue
        n=max(1,int(np.ceil(g.length/14)))
        for i in range(n):
            q=substring(g,g.length*i/n,g.length*(i+1)/n)
            if paved.distance(q.centroid)<SET+4: a,b=q.coords[0],q.coords[-1];walls.append([round(v,2) for v in(*a,*b)]);wl+=q.length
# the middles
import heapq
def route(I,a,b,step=5,clear=15):
    """a lane from a to b through the free middle, keeping away from the houses"""
    x0,z0,x1,z1=I.bounds;nx,nz=int((x1-x0)/step)+2,int((z1-z0)/step)+2;from_=lambda p:(int(round((p[0]-x0)/step)),int(round((p[1]-z0)/step)))
    from shapely.prepared import prep
    pi=prep(I);bd=I.boundary;C={}
    def cost(k):
        if k not in C:
            p=Point(x0+k[0]*step,z0+k[1]*step);C[k]=None if not pi.contains(p) else 1+max(0,(34-bd.distance(p))/34)**2*6+(30 if bd.distance(p)<clear else 0)
        return C[k]
    near=lambda p:min(((i,j) for i in range(nx) for j in range(nz) if cost((i,j)) is not None),key=lambda k:(x0+k[0]*step-p[0])**2+(z0+k[1]*step-p[1])**2)
    s0,e0=near(a),near(b);Q=[(0,s0)];D={s0:0};V={}
    while Q:
        d,k=heapq.heappop(Q)
        if k==e0: break
        if d>D[k]: continue
        for i in(-1,0,1):
            for j in(-1,0,1):
                q=(k[0]+i,k[1]+j)
                if (i or j) and 0<=q[0]<nx and 0<=q[1]<nz and cost(q) is not None:
                    v=d+cost(q)*np.hypot(i,j)
                    if v<D.get(q,1e9): D[q]=v;V[q]=k;heapq.heappush(Q,(v,q))
    if e0 not in D: return None
    P=[e0]
    while P[-1]!=s0: P.append(V[P[-1]])
    P=np.array([(x0+i*step,z0+j*step) for i,j in P[::-1]])
    for _ in range(12): P[1:-1]=(P[:-2]+2*P[1:-1]+P[2:])/4
    return P
from shapely import maximum_inscribed_circle
mid=[];lanes=[];MEET=None
for bi,F,gp in inner:
    I=F.difference(HU.buffer(2)).difference(lots.buffer(2)).buffer(-6).buffer(6)
    parts=sorted([g for g in (I.geoms if hasattr(I,'geoms') else [I]) if g.area>350],key=lambda g:-g.area)
    has=[g for g in gates if g['b']==bi and not g.get('temple')];tg=[g for g in gates if g['b']==bi and g.get('temple')]
    for k,g in enumerate(parts):
        ti=g.intersection(temple).area;deal=lots.distance(g)<6
        kind='temple' if ti>6000 else 'yard' if (deal and g.area>5000 and k==0) else 'park' if (g.area>9000 and k==0) else 'garden'
        m=dict(kind=kind,area=round(g.area),poly=[[round(v,2) for v in p] for p in g.simplify(1).exterior.coords],b=bi)
        q=maximum_inscribed_circle(g,tolerance=2);m['c']=[round(v,1) for v in q.coords[0]];m['r']=round(q.length,1)
        ends=[np.array([h['x'],h['z']])+np.array([h['nx'],h['nz']])*50 for h in (tg+has if kind=='temple' else has)]
        if k==0 and kind in('park','yard') and len(ends)==2:
            r=route(g,*ends)
            if r is not None:
                st=[np.array([h['x'],h['z']])-np.array([h['nx'],h['nz']])*6 for h in has];lanes.append(dict(b=bi,kind=kind,pts=[[round(float(v),1) for v in p] for p in np.vstack([st[0],ends[0]-(ends[0]-st[0])*.2,r,ends[1]-(ends[1]-st[1])*.2,st[1]])]))
        if kind=='park':
            fr=g.buffer(-9);mine=[l for l in lanes if l['b']==bi]
            if mine: fr=fr.difference(LineString(mine[-1]['pts']).buffer(20))
            fr=max(fr.geoms,key=lambda q:maximum_inscribed_circle(q,tolerance=3).length) if hasattr(fr,'geoms') and len(fr.geoms) else fr
            if fr.area>1500:
                q=maximum_inscribed_circle(fr,tolerance=2);
                if q.length>20: m['pond']=[round(q.coords[0][0],1),round(q.coords[0][1],1),round(min(q.length-6,34),1)]
        mid.append(m)
# a shortcut must be clear: 22 wide plus 2 on each side
from collections import defaultdict
lz=[LineString(l['pts']).buffer(13) for l in lanes];bad=[i for i,P in enumerate(H) if any(g.intersects(P) for g in lz)]
placed=[h for i,h in enumerate(placed) if i not in bad];H=[p for i,p in enumerate(H) if i not in bad];T=STRtree(H);HU=unary_union(H);print('removed beside shortcuts',len(bad))
ov=sum(1 for i,P in enumerate(H) for j in T.query(P) if j>i and H[j].intersection(P).area>.01)
print('buildings',len(placed),Counter(p['t'] for p in placed)); print('overlaps',ov,'on street',sum(P.intersects(paved) for P in H),'walls',len(walls),round(wl))
lt=0;lb=0
for bi,F,gp in inner:
    R=LineString(F.exterior.coords)
    for s in np.arange(0,R.length,4):
        p=R.interpolate(s)
        if paved.distance(p)<SET+3 and lots.distance(p)>6: lt+=1;lb+=HU.distance(p)<4
print('street line built',round(100*lb/lt),'%  middles',Counter(m['kind'] for m in mid),'gates',len(gates),'blocks',len(inner))
print('same type side by side',sum(1 for a,b in zip(placed,placed[1:]) if a['t']==b['t'] and np.hypot(a['x']-b['x'],a['z']-b['z'])<50))
json.dump(dict(kit={k:list(v) for k,v in KIT.items()},houses=placed,walls=walls,mid=mid,gates=gates,lanes=lanes),open('houses2.json','w'))

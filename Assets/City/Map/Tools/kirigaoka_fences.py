# v5.8: one wooden fence line behind all houses, open at shortcuts and parking entrances
from kirigaoka_geo import *
import shapely,shapely.ops as so
from collections import Counter
P='/home/claude/car-game/Assets/City/Map/Data/';N=json.load(open(P+'kirigaoka_buildings.json'));assert N['version']=='v5.7'
src=open('kirigaoka_lamps.py').read();exec(src[src.index("A=[LineString"):src.index("DOOR=dict")])
HB=[(q,p) for q,p in HB if q[1]!='Kiri_PlayerHome']+[(q,p) for q,p in HB if q[1]=='Kiri_PlayerHome'];HT=shapely.STRtree([p for _,p in HB]);HU=unary_union([p for _,p in HB])
LANE=unary_union([LineString(m['lane']).buffer(14,cap_style=2) for m in N['middles'] if m['lane']]+[LineString([q[:2],q[2:]]).buffer(14) for p in N['parking'] for q in p['links']])
PKU=unary_union(list(PK.values()));TER=unary_union([box(t['x']-t['w']/2-2,t['zc']-t['d']/2-t['apron']-2,t['x']+t['w']/2+2,t['zc']+t['d']/2+1.6*t['steps']+2) for t in N['terraces']])
BLOCK=unary_union([Point(v[:2]).buffer(1.9) for k in('lamps','vending') for L in N[k].values() for v in L]+[PKU.buffer(.7),PU.buffer(1),TER,ASPH.buffer(.7)]);[shapely.prepare(g) for g in(HU,LANE,BLOCK,ASPH)]
COURT={c['middle'] for c in N['courts']};GWL=[LineString([w[:2],w[2:4]]) for w in N['walls']];GT=shapely.STRtree(GWL)
NEAR=1.9   # back overhang of the models is at most 1.43
ok=lambda e:e.distance(HU)>=1.8 and not e.intersects(BLOCK) and not e.intersects(LANE)
lines=[]
def tidy(pts,closed):
    pts=[np.array(p) for p in pts]
    while len(pts)>(4 if closed else 2):
        c=[];n=len(pts)
        for i in range(0 if closed else 1,n if closed else n-1):
            p,q,r=pts[i-1],pts[i],pts[(i+1)%n];ar=abs((q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0]))/2;s=min(np.hypot(*(p-q)),np.hypot(*(q-r)))
            if ar<(130 if s<14 else 45): c.append((ar,i))
        for ar,i in sorted(c,key=lambda v:v[0]):
            if ok(LineString([pts[i-1],pts[(i+1)%n]])): del pts[i];break
        else: break
    return pts
F=[]
def parts(g): return [q for q in getattr(g,'geoms',[g]) if not q.is_empty]
def follow(houses,r,zone,off=2.3):
    """the outline of a row of houses, gaps up to 2r closed, where it lies in zone"""
    c=unary_union(houses).buffer(r).buffer(-r).buffer(off,join_style=2,mitre_limit=1.6)
    l=unary_union([LineString(x.coords) for q in parts(c) for x in [q.exterior]+list(q.interiors)]).intersection(zone).difference(LANE).difference(BLOCK).difference(HU.buffer(1.88))
    l=so.linemerge(l) if l.geom_type=='MultiLineString' else l
    return [q for q in parts(l) if q.geom_type=='LineString' and q.length>=7]
for m in N['middles']:
    if m['id'] in COURT: continue
    g=MID[m['id']].buffer(.05);near=[HB[i][1] for i in HT.query(g.buffer(8)) if HB[i][1].distance(g)<8]
    if not near: continue
    zone=g.buffer(4.2)
    big=m['kind'] in('park','yard') 
    for q in follow(near,16 if big else 6,zone.union(unary_union(near).buffer(16).buffer(-16).intersection(g.buffer(40))) if big else zone):
        t=tidy(list(q.coords),False);F.append(t)
FU=unary_union([LineString(f) for f in F])
# houses that still have an open back (a street, a pad or nothing behind them)
def covered(q,p,FU,reach=16):
    f=np.array(q[4:6]);r=np.array([-f[1],f[0]]);w,d,_=N['kit'][q[1]];c=np.array(q[2:4])-f*d/2;n=0
    for k in(-.35,0,.35):
        a=c+r*w*k;ray=LineString([a,a-f*16])
        if ray.intersects(FU) or any(HB[i][0][0]!=q[0] and HB[i][1].intersects(LineString([a,a-f*5])) for i in HT.query(ray)): n+=1
    return n
WL=unary_union([LineString([np.array(w[1:3])-np.array(w[4:6])*8,np.array(w[1:3])+np.array(w[4:6])*8]) for c in N['courts'] for w in c['walls']])
extra=0;why=Counter();FW=unary_union([FU]+[WL])
left=[(q,p) for q,p in HB if q[1]!='Kiri_PlayerHome' and covered(q,p,FW)<2]
strip=[]
for q,p in left:
    f=np.array(q[4:6]);w,d,_=N['kit'][q[1]];c=np.array(q[2:4])-f*(d/2)
    if LineString([c,c-f*55]).intersects(WL): why['temple wall behind']+=1;continue
    strip.append(fr(*(c-f*2.4),*f,w+5,2.2,1.6))
Z=unary_union(strip).difference(FU.buffer(1.2)) if strip else Polygon()
for q in follow([p for _,p in left],5,Z,2.2):
    F.append(tidy(list(q.coords),False));extra+=1
FU=unary_union([LineString(f) for f in F]);cov=Counter(covered(q,p,FU)>=2 for q,p in HB if q[1]!='Kiri_PlayerHome')
courtback=0
for q,p in HB:
    if q[1]!='Kiri_PlayerHome' and covered(q,p,FU)<2 and covered(q,p,unary_union([FU,WL]))>=2: courtback+=1
unc=Counter()
for q,p in HB:
    if q[1]=='Kiri_PlayerHome' or covered(q,p,unary_union([FU,WL]))>=2: continue
    f=np.array(q[4:6]);c=np.array(q[2:4])-f*(N['kit'][q[1]][1]/2);l=LineString([c-f*.2,c-f*60]);h=sorted([(l.intersection(g).distance(Point(c)),n) for n,g in dict(street=ASPH,pad=PU,lot=PKU,templewall=WL,shortcut=LANE).items() if l.intersects(g)]+[(l.intersection(HB[i][1]).distance(Point(c)),'house') for i in HT.query(l) if HB[i][0][0]!=q[0] and HB[i][1].intersects(l)])
    unc[(h[0][1],'<5' if h[0][0]<5 else '<12' if h[0][0]<12 else 'far') if h else 'open']+=1
print('not covered, and what is behind',dict(unc))
seg=[(a,b) for f in F for a,b in zip(f,f[1:]) if np.hypot(*(b-a))>.8]
print('lines',len(F),'segments',len(seg),'length',round(sum(np.hypot(*(b-a)) for a,b in seg)),'extra behind single houses',extra,'covered',dict(cov),'behind temple walls instead',courtback,dict(why))
G=unary_union([LineString([a,b]).buffer(.45,cap_style=2) for a,b in seg])
print('on houses',round(G.intersection(HU).area,2),'nearest house',round(G.distance(HU),2),'on asphalt',round(G.intersection(ASPH).area,2),'on lots',round(G.intersection(PKU).area,2),'pads',round(G.intersection(PU).area,2),'in shortcuts',round(G.intersection(LANE.buffer(-.6)).area,2))
# trees that stand in or on the fence move out of it
mv=0;lost=0;far=[]
for m in N['middles']:
    g=MID[m['id']].buffer(.05);T=m['trees'];lane=LineString(m['lane']).buffer(14) if m['lane'] else Polygon()
    for t in T:
        p=Point(t[:2])
        if G.distance(p)>=2.2: continue
        best=None
        for d in np.arange(2,40,1):
            for a in np.arange(0,2*np.pi,np.pi/18):
                q=Point(t[0]+d*np.cos(a),t[1]+d*np.sin(a))
                if not g.contains(q) or G.distance(q)<5.5 or HU.distance(q)<6 or lane.contains(q) or PKU.distance(q)<4 or ASPH.distance(q)<4 or PU.distance(q)<4: continue
                if m['pond'] and np.hypot(q.x-m['pond'][0],q.y-m['pond'][1])<m['pond'][2]+6: continue
                if any(o is not t and np.hypot(q.x-o[0],q.y-o[1])<11 for o in T): continue
                best=q;break
            if best: break
        if best: far.append(round(best.distance(p)));t[0],t[1]=round(best.x,1),round(best.y,1);mv+=1
        else: lost+=1;print('no spot',m['id'],m['kind'],t)
print('trees moved',mv,'by',sorted(far),'no spot',lost,'still at the fence',sum(G.distance(Point(t[:2]))<2.2 for m in N['middles'] for t in m['trees']),'total',sum(len(m['trees']) for m in N['middles']))
print('ponds hit',sum(bool(m['pond']) and G.distance(Point(m['pond'][:2]))<m['pond'][2]+1 for m in N['middles']))
fix=[v for k in('lamps','vending') for L in N[k].values() for v in L if G.distance(Point(v[:2]))<1.5];print('lamps or machines at the fence',len(fix))
N['fences']=[[round(float(v),2) for p in f for v in p] for f in F]
N['version']='v5.8';json.dump(N,open('kirigaoka_buildings.json','w'),separators=(',',':'));import os;print(os.path.getsize('kirigaoka_buildings.json')//1024,'KB')
import cv2
def draw(x0,z0,x1,z1,S,o):
    im=np.full((int((z1-z0)*S),int((x1-x0)*S),3),225,np.uint8);T=lambda c:np.round((np.asarray(c)[:,:2]-[x0,z0])*S*16).astype(np.int32)
    def pg(g,col):
        for q in getattr(g,'geoms',[g]):
            if q.geom_type=='Polygon': cv2.fillPoly(im,[T(r.coords) for r in [q.exterior]+list(q.interiors)],col,cv2.LINE_AA,4)
    v=box(x0,z0,x1,z1)
    for m in N['middles']:
        if MID[m['id']].intersects(v): pg(MID[m['id']],dict(park=(140,200,150),garden=(160,212,170),yard=(185,180,175),temple=(170,195,225))[m['kind']])
    pg(ASPH.intersection(v),(88,80,76));pg(unary_union([LineString(m['lane']).buffer(11) for m in N['middles'] if m['lane']]).intersection(v),(135,130,125));pg(PKU,(125,95,62));pg(PU,(200,80,170));pg(HU.intersection(v),(120,150,205))
    for w in GWL: cv2.polylines(im,[T(w.coords)],False,(110,125,135),1,cv2.LINE_AA,4)
    for f in F: cv2.polylines(im,[T(f)],False,(20,40,190),max(2,int(1.6*S)),cv2.LINE_AA,4)
    cv2.imwrite(o,im)
draw(1380,-2560,3700,-700,.68,'/tmp/f_all.png');draw(2230,-1900,3130,-1300,1.7,'/tmp/f_zoom.png')

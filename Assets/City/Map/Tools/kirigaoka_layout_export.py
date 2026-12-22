import json,numpy as np,shapely,random
from collections import Counter
from shapely.geometry import LineString,Point,Polygon
from shapely.ops import unary_union
H=json.load(open('houses2.json'));K=json.load(open('/home/claude/mapgen/out/kirigaoka.json'));S={r['id']:(LineString(r['pts']),r['w']) for r in K['roads']}
pl=K['plane'];pn=lambda x,z:pl['gx']*(x-pl['x0'])+pl['gz']*(z-pl['z0'])+pl['y']
MODEL=dict(shophouse='Kiri_Shop',machiya='Kiri_RowHouse',corner='Kiri_CornerStore',oldhouse='Kiri_OldHouse',modern='Kiri_ModernHouse',apartment='Kiri_Apartment',kura='Kiri_Storehouse',home='Kiri_PlayerHome')
near=lambda p:min(S,key=lambda k:S[k][0].distance(p)-S[k][1]/2)
def front(h):
    d=H['kit'][h['t']][1];return Point(h['x']+h['fx']*(d/2+2),h['z']+h['fz']*(d/2+2))
B=[]
for i,h in enumerate(H['houses']): B.append([f'K{i+1:04d}',MODEL[h['t']],h['x'],h['z'],h['fx'],h['fz'],h['y'],h['drop'],near(front(h)),h['v']%3])
W=[[*w,near(Point((w[0]+w[2])/2,(w[1]+w[3])/2))] for w in H['walls'] if np.hypot(w[0]-w[2],w[1]-w[3])>=1.5]
rects=[]
for h in H['houses']:
    w,d,_=H['kit'][h['t']];f=np.array([h['fx'],h['fz']]);r=np.array([-f[1],f[0]]);c=np.array([h['x'],h['z']]);rects.append(Polygon([c+r*a*w/2+f*b*d/2 for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]))
lz=unary_union([LineString(l['pts']).buffer(14) for l in H['lanes']])
random.seed(3);mids=[];halls=[]
exec(open('render2.py').read().split("pond=lambda")[0].split("trees=[]")[0].split("K=json")[0]) if False else None
for n,m in enumerate(H['mid']):
    g=Polygon(m['poly']).buffer(0);l=[q for q in H['lanes'] if q['b']==m['b']] if m['kind'] in('park','yard') else []
    t=[[round(v,2) for c in list(q.exterior.coords)[:3] for v in c] for q in shapely.constrained_delaunay_triangles(g).geoms]
    gg=g.buffer(-6);tr=[]
    if not gg.is_empty:
        b=gg.bounds;want=int(m['area']/{'park':1500,'garden':900,'yard':6000,'temple':3500}[m['kind']])+1
        hall=Point(m['c']).buffer(46) if m['kind']=='temple' and m['area']>6000 else None
        for _ in range(want*40):
            if len(tr)>=want: break
            p=Point(random.uniform(b[0],b[2]),random.uniform(b[1],b[3]))
            if not gg.contains(p) or lz.distance(p)<4 or (hall and hall.contains(p)): continue
            if m.get('pond') and np.hypot(p.x-m['pond'][0],p.y-m['pond'][1])<m['pond'][2]+8: continue
            if m['kind'] in('yard','temple') and gg.boundary.distance(p)>9: continue
            if any((p.x-q[0])**2+(p.y-q[1])**2<300 for q in tr): continue
            tr.append([round(p.x,1),round(p.y,1),round(random.uniform(.75,1.15) if m['kind']=='park' else random.uniform(.55,.8),2)])
    if m['kind']=='temple' and m['area']>6000: halls.append([*m['c'],m['r']])
    mids.append(dict(id=f'M{n+1:03d}',block=m['b'],kind=m['kind'],tris=t,trees=tr,pond=m.get('pond'),lane=[[round(v,1) for v in c] for c in LineString(l[0]['pts']).simplify(.6).coords] if l and not any(q['block']==m['b'] and q.get('lane') for q in mids) else None))
# lamps and lantern strings for the shopping street
def deco(k):
    l,w=S[k];oth=unary_union([o.buffer(w2/2+10) for q,(o,w2) in S.items() if q!=k]+[lz.buffer(4)]);lamps=[];lan=[];sd=1
    R=unary_union(rects)
    for s in np.arange(28,l.length-20,42):
        a=np.array(l.interpolate(s).coords[0]);e=np.array(l.interpolate(s+1).coords[0])-a;e/=np.hypot(*e);n=np.array([-e[1],e[0]])*sd;p=a+n*(w/2+1.5)
        if oth.contains(Point(p)) : continue
        if R.distance(Point(p))<1: continue
        lamps.append([round(float(v),3) for v in(*p,*(-n))]);sd=-sd
    for s in np.arange(48,l.length-20,64):
        a=np.array(l.interpolate(s).coords[0]);e=np.array(l.interpolate(s+1).coords[0])-a;e/=np.hypot(*e)
        if not oth.contains(Point(a)): lan.append([round(float(v),3) for v in(*a,*e,w)])
    return lamps,lan
la,ls=deco('kg_014')
D=dict(version='v5.0',plane=pl,note='Approved by the owner 22 Dec 2026. buildings: id, model, x, z, front x, front z, floor y (highest ground corner), drop to the lowest corner, street, colour version 0-2.',
 kit={MODEL[k]:v for k,v in H['kit'].items()},buildings=B,walls=W,middles=mids,temples=halls,lamps={'kg_014':la},lanterns={'kg_014':ls})
json.dump(D,open('kirigaoka_buildings.json','w'),separators=(',',':'))
T=[b for b in B if b[8]=='kg_014'];print('test street',len(T),Counter(b[1] for b in T),'walls',sum(w[4]=='kg_014' for w in W),'lamps',len(la),'strings',len(ls))
print('homes',[ (b[0],b[8]) for b in B if b[1]=='Kiri_PlayerHome'])
L=S['kg_014'][0]
for m in mids:
    if m['lane'] and min(L.distance(Point(m['lane'][0])),L.distance(Point(m['lane'][-1])))<S['kg_014'][1]/2+6: print('lane block on test street',m['id'],m['kind'],m['block'],'trees',len(m['trees']),'tris',len(m['tris']))
import os;print(os.path.getsize('kirigaoka_buildings.json')//1024,'KB','trees',sum(len(m['trees']) for m in mids),'lanes',sum(bool(m['lane']) for m in mids),'temples',halls,'street width',S['kg_014'][1])
# vending machines: against the longest garden walls of the test street
st=sorted([w for w in W if w[4]=='kg_014' and np.hypot(w[0]-w[2],w[1]-w[3])>7],key=lambda w:-np.hypot(w[0]-w[2],w[1]-w[3]))[:5];v=[]
for w in st:
    a=np.array([(w[0]+w[2])/2,(w[1]+w[3])/2]);q=np.array(L.interpolate(L.project(Point(a))).coords[0]);n=(q-a)/np.hypot(*(q-a));v.append([round(float(t),3) for t in(*(a+n*1.95),*n)])
D['vending']={'kg_014':v};json.dump(D,open('kirigaoka_buildings.json','w'),separators=(',',':'));print('vending',len(v))

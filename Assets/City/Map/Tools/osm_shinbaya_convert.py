import json,numpy as np
from shapely.geometry import LineString, MultiLineString, box as sbox, Point
from shapely.ops import linemerge, unary_union, snap
K=3.57; CX,CZ=1979,1108; H=399; S=7.91667
GROUP={'T':'ave','P':'ave','S':'ave','3':'main','u':'side','r':'side'}
ways=[]
for ln in open('shibuya_osm.txt'):
    c,n,f,pts=ln.rstrip('\n').split('|')
    if c not in GROUP: continue
    P=[tuple(float(v) for v in p.split(',')) for p in pts.split()]
    ways.append((GROUP[c],n,LineString(P)))
B=sbox(-H,-H,H,H)
kept={'ave':[],'main':[],'side':[]}
def covered(g,others,tol):
    if not others: return 0
    u=unary_union(others).buffer(tol); return g.intersection(u).length/max(g.length,1e-6)
for grp,tol,higher in (('ave',24,[]),('main',13,['ave']),('side',10,['ave','main'])):
    cand=sorted([w for w in ways if w[0]==grp],key=lambda w:-w[2].length)
    for _,n,g in cand:
        hi=[x for h in higher for x in kept[h]]
        if covered(g,hi,tol)>0.6 or covered(g,kept[grp],tol)>0.6: continue
        kept[grp].append(g)
out=[]
allg=[]
for grp in ('ave','main','side'):
    m=linemerge(unary_union(kept[grp]))
    for g in (m.geoms if hasattr(m,'geoms') else [m]):
        c=g.intersection(B)
        for p in (c.geoms if hasattr(c,'geoms') else [c]):
            if p.geom_type!='LineString' or p.length<14: continue
            out.append([grp,p.simplify(1.0)])
# snap ends to nearby lines (T-junctions) and to the box edge
lines=[g for _,g in out]
edge=B.exterior
# bridge gaps inside one avenue (left where the two carriageways were merged): end-to-end, within 90 m, lined up within 35 deg
import math
def tang(co,e):
    a=np.array(co[0] if e==0 else co[-1]); b=np.array(co[min(2,len(co)-1)] if e==0 else co[max(-3,-len(co))])
    v=a-b; return v/max(np.hypot(*v),1e-9)
pcs=[[g2,list(h.coords)] for g2,h in out]
for i,(g1,c1) in enumerate(pcs):
    if g1!='ave': continue
    for e1 in (0,-1):
        p1=np.array(c1[e1]); t1=tang(c1,e1); best=None
        if Point(p1).distance(edge)<9: continue
        for j,(g2,c2) in enumerate(pcs):
            if j==i or g2!='ave': continue
            for e2 in (0,-1):
                p2=np.array(c2[e2]); v=p2-p1; d=np.hypot(*v)
                if d<1 or d>90: continue
                u=v/d; t2=tang(c2,e2)
                if np.dot(u,t1)>math.cos(math.radians(35)) and np.dot(-u,t2)>math.cos(math.radians(35)) and (best is None or d<best[0]): best=(d,p2)
        if best is None:  # cast ahead along the avenue (35 deg cone) onto any other avenue line within 90 m
            for ang in (0,-12,12,-24,24,-35,35):
                ca,sa=math.cos(math.radians(ang)),math.sin(math.radians(ang)); t=np.array([t1[0]*ca-t1[1]*sa,t1[0]*sa+t1[1]*ca])
                ray=LineString([tuple(p1+t*1.0),tuple(p1+t*90)])
                for j,(g2,c2) in enumerate(pcs):
                    if j==i or g2!='ave': continue
                    x=ray.intersection(LineString(c2))
                    if x.is_empty: continue
                    pts=[x] if x.geom_type=='Point' else ([Point(c) for g_ in x.geoms for c in g_.coords] if hasattr(x,'geoms') else [Point(c) for c in x.coords])
                    for q in pts:
                        d=q.distance(Point(p1))
                        if best is None or d<best[0]: best=(d,np.array([q.x,q.y]))
                if best: break
        if best:
            q=tuple(best[1]); c1.insert(0,q) if e1==0 else c1.append(q)
out=[(g,LineString(c)) for g,c in pcs]
res=[]
RANK={'ave':3,'main':2,'side':1}
ends={i:[Point(g.coords[0]),Point(g.coords[-1])] for i,(_,g) in enumerate(out)}
for i,(grp,g) in enumerate(out):
    co=list(g.coords)
    for e in (0,-1):
        p=Point(co[e])
        if edge.distance(p)<9: q=edge.interpolate(edge.project(p)); co[e]=(q.x,q.y); continue
        tol=26 if grp=='ave' else 13
        # 1) another piece of the same class ending close by: join end to end
        jb=None
        for j,(g2,h) in enumerate(out):
            if j==i or g2!=grp: continue
            for q in ends[j]:
                d=q.distance(p)
                if 0.3<d<tol and (jb is None or d<jb[0]): jb=(d,q)
        if jb:
            q=jb[1]; co.insert(0,(q.x,q.y)) if e==0 else co.append((q.x,q.y)); continue
        # 2) otherwise the nearest line of the highest class within reach (T-junction)
        best=None
        for j,(g2,h) in enumerate(out):
            if j==i: continue
            d=h.distance(p)
            if d<0.5 or d>=tol: continue
            key=(-RANK[g2],d)
            if best is None or key<best[0]: best=(key,h)
        if best:
            q=best[1].interpolate(best[1].project(p)); co.insert(0,(q.x,q.y)) if e==0 else co.append((q.x,q.y))
    res.append((grp,co))
W={'ave':64,'main':48,'side':28}
data=[dict(group=g,width=W[g],plan=[[round((x*K+CX+4750)/S,2),round((z*K+CZ+4750)/S,2)] for x,z in co]) for g,co in res]
json.dump(data,open('/home/claude/mapgen/data_shinbaya.json','w'))
from collections import Counter
print(len(data),Counter(d['group'] for d in data),'total km',round(sum(LineString(c).length for _,c in res)/1000,2))

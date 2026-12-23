# v5.5: paths of M001 and M011 kept clear of the court walls, pagoda terrace 4 studs shorter at the front. Walls, beds, trees unchanged.
from kirigaoka_geo import *
import heapq
s=open('kirigaoka_courts.py').read();exec(s[s.index("def foot("):s.index("for mid in OPEN:")])
N=json.load(open('/home/claude/car-game/Assets/City/Map/Data/kirigaoka_buildings.json'));assert N['version']=='v5.4'
CT={c['middle']:c for c in N['courts']};LEN={1:16,2:8,3:7.7};DP={1:6.4,2:6.4,3:7.7}
def walls(c): return unary_union([LineString([np.array(w[1:3])+np.array(w[4:6])*LEN[w[0]]*w[6]/2*k for k in(-1,1)]).buffer(DP[w[0]]/2,cap_style=2) for w in c['walls']])
# pagoda terrace: front edge from 33 to 29 studs before the pagoda's middle
t=[t for t in N['terraces'] if t['id']=='T5'][0];zf=t['z']+29;zb=t['zc']-t['d']/2;t['d']=round(zf-zb,2);t['zc']=round((zf+zb)/2,2);n=0
while t['y']-(n+1)>Y(t['x'],zf+1.6*(n+.5))-.17+.3: n+=1
t['steps']=n;print('pagoda steps',n,'end',zf+1.6*n)
seg=lambda p:LineString([p[:2],p[2:4]]).buffer(p[4]/2,cap_style=2)
def finish(mid,P,J):
    c=CT[mid];U=unary_union([seg(p) for p in P]+[Point(j[:2]).buffer(j[2]) for j in J]);W=walls(c);ob=unary_union([foot(t) for t in N['terraces'] if t['middle']==mid])
    things=unary_union([Point(q[:2]).buffer(q[2]+1.2) for q in c['beds']+c['pond']]+[box(q[0]-q[2]/2-1.2,q[1]-q[3]/2-1.2,q[0]+q[2]/2+1.2,q[1]+q[3]/2+1.2) for q in c['zen']])
    print(mid,'path on wall',round(U.intersection(W).area,2),'nearest',round(U.distance(W),2),'on beds',round(U.intersection(things).area,2),'on temple steps',round(U.intersection(ob).area,1),'on houses',round(U.intersection(HU).area,2))
    assert U.intersection(W).area<.01 and U.intersection(things).area<.01
    E=U.simplify(.5);cut=unary_union([ob.buffer(.5),RU.buffer(4),HU.buffer(2),W.buffer(.7)]);edge=[]
    for r in [E.exterior]+list(E.interiors):
        l=r.difference(cut)
        for q in getattr(l,'geoms',[l]):
            for a,b in zip(q.coords,list(q.coords)[1:]):
                if np.hypot(a[0]-b[0],a[1]-b[1])>1: edge.append([round(float(v),3) for v in(*a,*b)])
    L=[l for l in c['lamps'] if U.distance(Point(l[:2]))>1.5];print('  lamps',len(c['lamps']),'->',len(L))
    c.update(paths=[[round(float(v),3) for v in p] for p in P],joints=[[round(float(v),3) for v in j] for j in J],edges=edge,lamps=L);return U,W,ob
# M001: the ring's south-east corner is cut off along the wall
c=CT['M001'];P=[p[:] for p in c['paths']];z1=-1815
i=[k for k,p in enumerate(P) if p[0]==p[2]==2678][0];k=[k for k,p in enumerate(P) if p[2]==2668 and p[1]==z1][0]
a,b=(2678,-1846),(2647,-1815);P[i][3]=a[1];P[k][2]=b[0];P.append([*a,*b,20,.11]);J=c['joints']+[[*a,10],[*b,10]]
r1=finish('M001',P,J)
# M011: link pagoda - hall between the steps and the wall
c=CT['M011'];W=walls(c);T=[t for t in N['terraces'] if t['middle']=='M011'];ob=unary_union([foot(t) for t in T])

P=[];seen=set()
for p in c['paths']:
    k=tuple(p[:4])
    if k in seen: continue
    seen.add(k);P.append(p[:])
P=[p for p in P if p[:2] not in([2647.0,-2247.4],[2689.0,-2247.4])]
q=[p for p in P if p[2:4]==[2647.0,-2247.4]][0];q[2:4]=[2650,-2251]
P.append([2646,-2253.4,2678,-2253.4,22,.13]);l=[(2672,-2254.5),(2693,-2263),(2741.6,-2273.4)]
P+=[[*l[0],*l[1],19,.11],[*l[1],*l[2],19,.09]]
J=[j for j in c['joints'] if j[:2] not in([2647.0,-2247.4],[2689.0,-2247.4])]+[[2650,-2251,10],[*l[1],9.5]]
r2=finish('M011',P,J)
U,W,ob=r2;c=CT['M011'];B=U.buffer(2.4);L=c['lamps'];solid=unary_union([ob,W,HU,WU,RU.buffer(6)]+[Point(q[:2]).buffer(q[2]+1.5) for q in c['beds']]+[box(q[0]-q[2]/2-2,q[1]-q[3]/2-2,q[0]+q[2]/2+2,q[1]+q[3]/2+2) for q in c['zen']])
for r in [B.exterior]+list(B.interiors):
    for d in np.arange(4,r.length,6):
        p=r.interpolate(d);near=U.interpolate(0) if False else U.exterior.interpolate(U.exterior.project(p));n=np.array([near.x-p.x,near.y-p.y]);n/=np.hypot(*n)
        if MID['M011'].contains(p) and solid.distance(p)>1.8 and all(np.hypot(p.x-l[0],p.y-l[1])>34 for l in L): L.append([round(float(v),3) for v in(p.x,p.y,*n)])
print('lamps M011',len(L),'on path',sum(U.distance(Point(l[:2]))<1.5 for l in L))
# a car (7.2 wide, half a stud of room each side) from every way in to every other, on the paths only
for mid,(U,W,ob) in dict(M001=r1,M011=r2,M022=(unary_union([seg(p) for p in CT['M022']['paths']]+[Point(j[:2]).buffer(j[2]) for j in CT['M022']['joints']]),walls(CT['M022']),Polygon())).items():
    free=U.buffer(.01).difference(unary_union([W,ob,HU,WU]+[Point(x[:2]).buffer(1.2) for x in CT[mid]['lamps']]).buffer(4.1));g=max(getattr(free,'geoms',[free]),key=lambda q:q.area);e=[p[:2] for p in CT[mid]['paths'] if RU.distance(Point(p[:2]))<3]
    print(mid,'ways joined on the paths',[round(g.distance(Point(x)),1) for x in e],'wall on path',round(U.intersection(W).area,2))
    # half-width kept free along the middle lines
    print('  narrowest wall to a path middle line',round(min(LineString([p[:2],p[2:4]]).distance(W) for p in CT[mid]['paths']),1))
N['version']='v5.5';json.dump(N,open('kirigaoka_buildings.json','w'),separators=(',',':'))

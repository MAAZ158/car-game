# v5.9: five small spots from M5b
from kirigaoka_geo import *
P='/home/claude/car-game/Assets/City/Map/Data/';N=json.load(open(P+'kirigaoka_buildings.json'));assert N['version']=='v5.8'
CP=unary_union([LineString([p[:2],p[2:4]]).buffer(p[4]/2+1.6) for c in N['courts'] for p in c['paths']]+[Point(j[:2]).buffer(j[2]+1.6) for c in N['courts'] for j in c['joints']])
F=[];cut=0
for f in N['fences']:
    l=LineString([f[i:i+2] for i in range(0,len(f),2)])
    if l.intersects(CP):
        cut+=1;d=l.difference(CP)
        for q in getattr(d,'geoms',[d]):
            if not q.is_empty and q.length>5: F.append([round(v,2) for p in q.coords for v in p])
    else: F.append(f)
N['fences']=F;print('fences shortened',cut,'pieces',sum(len(f)//2-1 for f in F))
for k,L in N['lamps'].items():
    for l in L:
        if min(np.hypot(l[0]-3301,l[1]+1511),np.hypot(l[0]-3665,l[1]+2394))<3: print('lamp out',k,l,'pad',round(PU.distance(Point(l[:2])),1))
    N['lamps'][k]=[l for l in L if min(np.hypot(l[0]-3301,l[1]+1511),np.hypot(l[0]-3665,l[1]+2394))>=3]
near=[(k,l[:2],round(PU.distance(Point(l[:2])),1)) for k,L in N['lamps'].items() for l in L if PU.distance(Point(l[:2]))<25];print('other lamps near a dealership',near)
for k,L in N['lanterns'].items():
    for i,q in enumerate(L):
        for s in(-1,1):
            x,z=q[0]-q[3]*s*(q[4]/2+3),q[1]+q[2]*s*(q[4]/2+3)
            if np.hypot(x-3032,z+1669)<3:
                print('string',k,q)
                # 2 studs along the street, away from the round corner
                L[i]=None
    N['lanterns'][k]=[q for q in L if q]
N['version']='v5.9';json.dump(N,open('kirigaoka_buildings.json','w'),separators=(',',':'));print({k:sum(map(len,N[k].values())) for k in('lamps','lanterns','vending')})

import json,math
from base import *;from lay import KIT,walk,roads
F=D+'ginmon.json';d=json.load(open(F))
S={'Gin_Flagship':(60,56,68),'Gin_PanelTower':(44,44,91),'Gin_Salon':(50,36,58),'Gin_Boutique':(34,36,43),'Gin_Townhouse':(30,36,58),'Gin_Clock':(80,80,64),'Gin_Hotel':(200,80,100),'Gin_Theatre':(130,90,60),'Gin_Department':(130,70,78),'Shin_ParkingGarage':(150,100,44)}
sz=lambda n:next(v for k,v in S.items() if n.startswith(k))
def rect(x,z,f,w,q):
    f=np.array(f,float);f/=np.hypot(*f);r=np.array([-f[1],f[0]]);c=np.array([x,z]);return Polygon([c+r*a*w/2+f*b*q/2 for a,b in((-1,-1),(1,-1),(1,1),(-1,1))])
bad=[(-1046,1204),(-850,1159),(-892,1213),(-795,1157)];C=np.array([-950.,1108.]);RO=154
old=[b for b in d['buildings'] if any(math.hypot(b[1]-x,b[2]-z)<3 for x,z in bad)];print('out',old)
d['buildings']=[b for b in d['buildings'] if b not in old]
gone=[(b[1]+b[3]*sz(b[0])[1]/2,b[2]+b[4]*sz(b[0])[1]/2) for b in old];d['carpets']=[c for c in d['carpets'] if all(math.hypot(c[0]-x,c[1]-z)>3 for x,z in gone)]
ring=Point(*C).buffer(RO);print('others on ring',[b[:3] for b in d['buildings'] if rect(*b[1:3],b[3:5],*sz(b[0])[:2]).intersects(Point(*C).buffer(142))])
B=[rect(*b[1:3],b[3:5],*sz(b[0])[:2]) for b in d['buildings']];lots=[rect(o['pos'][0],o['pos'][2],(o['look'][0],o['look'][2]),114,130) for o in Mk['dealership_plots']]
new=[]
for n in('Gin_Flagship_V1','Gin_PanelTower','Gin_Flagship_V1','Gin_PanelTower_B','Gin_Salon_V1'):
    best=None
    w,q,_=sz(n)
    for a in range(0,360,3):
        u=np.array([math.cos(math.radians(a)),math.sin(math.radians(a))])
        if u[1]<0.1: continue                     # south side: Ginmon's
        for e in range(1,30,3):
            c=C+u*(RO+q/2+e);r=rect(*c,-u,w,q)
            if r.intersects(ring) or r.intersects(walk) or any(r.distance(o)<1.2 for o in B) or any(r.distance(o)<5 for o in lots): continue
            v=e+abs(a-90)*.02
            if best is None or v<best[0]: best=(v,c,-u,r,a)
    if best and len(new)<4: new.append([n,*[round(float(v),1) for v in best[1]],*[round(float(v),4) for v in best[2]]]);B.append(best[3]);print('ring',n,best[4],new[-1])
# the rest: anywhere along a street of the two northern blocks
for b in new:
    d['buildings'].append(b)
    if 'Flagship' in b[0]: d['carpets'].append([round(b[1]+b[3]*28,1),round(b[2]+b[4]*28,1),b[3],b[4],7])
d['lamps']=[l for l in d['lamps'] if math.hypot(l[0]-C[0],l[1]-C[1])>144 and all(o.distance(Point(l[0],l[1]))>1.5 for o in B[-len(new):] or [Point(0,0)])]
d['planters']=[l for l in d['planters'] if math.hypot(l[0]-C[0],l[1]-C[1])>148 and all(o.distance(Point(l[0],l[1]))>6 for o in B[-len(new):] or [Point(0,0)])]
# blank side walls that look at a street
g=[]
for b,rc in zip(d['buildings'],B):
    k=b[0]
    if not k.startswith(('Gin_PanelTower','Gin_Salon','Gin_Boutique','Gin_Townhouse','Gin_Flagship')): continue
    w,q,h=sz(k);f=np.array(b[3:5]);r=np.array([-f[1],f[0]])
    for s in(-1,1):
        if k.startswith('Gin_Flagship') and s==(-1 if k.endswith('V1') else 1): continue
        n=r*s;p=np.array(b[1:3])+n*w/2;sweep=LineString([p+n*1,p+n*30]).buffer(q*.3,cap_style='flat')
        if any(o is not rc and o.intersects(sweep) for o in B): continue
        if LineString([p+n*2,p+n*34]).intersects(roads): g.append([round(float(p[0]),2),round(float(p[1]),2),round(float(n[0]),4),round(float(n[1]),4),q,h])
d['gables']=g;print('blank walls',len(g),'buildings',len(d['buildings']),'lamps',len(d['lamps']),'trees',len(d['planters']))
d['note']+='. gables: blank side walls to a street: x, z of the wall, its direction, width, height'
json.dump(d,open('/tmp/ginmon.json','w'),separators=(',',':'))

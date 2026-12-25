# N4: third pass: height, supports, platforms; writes Data/shinbaya_rail.json
import rail as q0, numpy as np, json, math, pickle
from shapely.geometry import LineString,Point,Polygon
from shapely.ops import unary_union,substring
from rail import g,nb,name,gy,rd,L,PL,D
l=substring(pickle.load(open('l.pkl','rb')),12,3815);LEN=l.length
hit=sorted({name(u)[:3] for u in nb if u.distance(l)<15.5});K=unary_union([u for u in nb if name(u)[:3] not in hit]+g['legs']);lots=g['lots']
ST=unary_union([x.buffer(r['width']/2) for r,x in rd if not r['id'].startswith('ring_c')]);LA=unary_union([LineString(o['p']).buffer(10.5) for o in L]);rc=[x for r,x in rd if r['id']=='ring_cross_s'][0]
def at(s):
    s=min(max(s,1),LEN-1);p,q=l.interpolate(s-1),l.interpolate(s+1);t=np.array([q.x-p.x,q.y-p.y]);t/=np.hypot(*t);c=l.interpolate(s);return np.array([c.x,c.y]),t,np.array([-t[1],t[0]])
T=[at(s)[1] for s in np.arange(0,LEN,20)];print('smallest radius',round(min(20/max(1e-6,math.acos(np.clip(T[i]@T[i+1],-1,1))) for i in range(len(T)-1))),'plots',round(l.distance(lots)),'hit',hit)
S=np.arange(0,LEN+9,10.);lo=[];hi=[]
for s in S:
    c,t,n=at(s);h=[gy(*(c+n*o)) for o in(-34,-17,0,17,34)];lo.append(max(h)+22);hi.append(45 if Point(c).distance(rc)<58 else 99)
lo,hi=np.array(lo),np.array(hi);y=np.minimum(lo+3,hi)
for _ in range(400):
    z=np.convolve(np.pad(y,6,'edge'),np.ones(13)/13,'valid');y=np.minimum(np.maximum(z,lo),hi)
print('deck',y.min().round(1),y.max().round(1),'over ground',(y-lo+22).min().round(1),(y-lo+22).max().round(1),'grade %',(np.abs(np.diff(y)).max()*10).round(1),'at ring road',[round(v,1) for v,s in zip(y,S) if Point(at(s)[0]).distance(rc)<45][:3]);Y=lambda s:float(np.interp(s,S,y))
sq=lambda c,t,n,a,b:Polygon([c+n*u*a/2+t*v*b/2 for u,v in((-1,-1),(1,-1),(1,1),(-1,1))])
def ok(p): return p.distance(K)>.7 and not p.intersects(ST) and not p.intersects(LA) and not p.intersects(lots)
sup=[];s=8.
while True:                                                     # one pillar in the middle where there is no street, a portal over the street
    c_=[]
    for u in np.arange(max(8,s-70),s+61,5):
        if sup and u-sup[-1][0]<44: continue
        c,t,n=at(u)
        if u>LEN-6: break
        if ok(sq(c,t,n,8,8)): c_.append((abs(u-s)*.3,u,'pillar',(0,0)))
        z=[next((float(w) for w in np.arange(15,72,.7) if ok(sq(c+n*w*e,t,n,7.2,7.2))),None) for e in(-1,1)]
        if None not in z: c_.append((abs(u-s)*.3+4+max(0,sum(z)-72)*.6,u,'portal',(-z[0],z[1])))
    if not c_: 
        s+=40
        if s>LEN: break
        continue
    b=min(c_);sup.append((float(b[1]),b[2],b[3]));s=b[1]+76
    if b[1]>LEN-50: break
G=np.diff([p[0] for p in sup]);print('supports',len(sup),'pillars',sum(p[1]=='pillar' for p in sup),'widest',sorted(round(p[2][1]-p[2][0]) for p in sup)[-8:],'gaps over 90',[(round(sup[i][0]),round(sup[i+1][0])) for i in range(len(G)) if G[i]>90],'end',round(LEN))
stops=[('Corner Station',1890.,1)]
lamps=[v for v in json.load(open(D+'shinbaya_buildings.json'))['lamps'] if l.distance(Point(v[0],v[2]))<14.5];print('lamps under the deck',len(lamps))
pickle.dump((l,S,y,sup,stops,hit),open('rail.pkl','wb'))

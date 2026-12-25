from rail import *
l=line(200);LEN=l.length
hit=[name(u)[:3] for u in nb if u.distance(l)<15];keep=[u for u in nb if name(u)[:3] not in hit];K=unary_union(keep+g['legs'])
def at(s):
    s=min(max(s,1),LEN-1)
    p,q=l.interpolate(max(s-1,0)),l.interpolate(min(s+1,LEN));t=np.array([q.x-p.x,q.y-p.y]);t/=np.hypot(*t);c=l.interpolate(s);return np.array([c.x,c.y]),t,np.array([-t[1],t[0]])
S=np.arange(0,LEN+1,10.);lo,hi=[],[]
rc=[x for r,x in rd if r['id']=='ring_cross_s'][0]
for s in S:
    c,t,n=at(s);h=[gy(*(c+n*o)) for o in(-34,-17,0,17,34)];lo.append(max(h)+20);hi.append(min(h[0],h[4],h[1],h[3])+30)
    if Point(c).distance(rc)<35+20: hi[-1]=min(hi[-1],45)
lo,hi=np.array(lo),np.array(hi);y=np.minimum(hi,np.maximum(lo+5,0));G=.03*10
for _ in range(60):                                              # gentle: at most 3 %, smooth
    for k in range(1,len(y)): y[k]=min(y[k],y[k-1]+G)
    for k in range(len(y)-2,-1,-1): y[k]=min(y[k],y[k+1]+G)
    z=np.convolve(np.pad(y,4,'edge'),np.ones(9)/9,'valid');y=np.minimum(z,hi)
print('height',y.min().round(1),y.max().round(1),'free under deck min',(y-lo+20).min().round(1),'at',S[(y-lo).argmin()],'grade',(np.abs(np.diff(y)).max()*10).round(1),'%');ks=[k for k,s in enumerate(S) if Point(at(s)[0]).distance(rc)<45];print('under ring road: deck',y[ks].round(1))
Y=lambda s:float(np.interp(s,S,y))
port=[];s=10.
def feet(s,w): c,t,n=at(s);return [Polygon([c+n*sd*w+n*a*3.8+t*b*3.8 for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]) for sd in(-1,1)]
W=35.7;bad=0;gap=[]
while s<LEN-5:
    best=None
    for d in(0,-10,10,-20,20,-30,30):
        for f in [feet(s+d,W)]:
            v=sum((60 if q.distance(K)<.5 else 0)+q.intersection(lanes).area*2+q.intersection(streets).area*1.5 for q in f)+abs(d)*.3
            if 5<s+d<LEN-5 and (best is None or v<best[0]): best=(v,s+d)
    port.append(best);s=best[1]+80
B2=[p for p in port if p[0]>15];print('portals',len(port),'gaps',max(np.diff([p[1] for p in port])),'bad',[(round(v),round(s)) for v,s in B2])
stops=[]
for n,(x,z) in(('North Avenue',(2546,370)),('Crossing East',(2628,1200)),('Tower Street',(1331,2304))):
    s0=l.project(Point(x,z));o=[]
    for s in np.arange(s0-160,s0+161,10):
        for sd in(-1,1):
            q=[at(s+k*40)[0]+at(s+k*40)[2]*sd*22 for k in(-1.5,-.5,.5,1.5)];ln=LineString([at(s-80)[0]+at(s-80)[2]*sd*22.3,at(s+80)[0]+at(s+80)[2]*sd*22.3]).buffer(9.2,cap_style='flat');o.append((round((20 if ln.distance(K)<1 else 0)+ln.intersection(lanes).area/20+abs(s-s0)/40,1),round(ln.distance(K),1),round(s),sd,round(Y(s)-gy(*at(s)[0]),1)))
    for sd in(-1,1): m=min(q for q in o if q[3]==sd);print(n,round(s0),m);stops.append((n,m[2],sd))
print('gone',hit,'len',LEN);pickle.dump((l,y,port,stops,hit),open('rail.pkl','wb'))

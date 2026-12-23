# v5.4: temple courts - walls behind the houses, stone paths, gravel, planted beds, lamps
import heapq,random,math,sys
from kirigaoka_geo import *
N=json.load(open('v53.json'));TR=N['terraces']
from shapely.affinity import rotate,translate
OPEN=dict(M001=[(3012,-2114),(2645,-2054),(2375,-1790)],M011=[(2938,-2475),(2880,-2357),(2556,-2262)],M022=[(2573,-1049),(2587,-921),(2259,-776)])
PW=20;out=[]
def foot(t,e=0): return box(t['x']-t['w']/2-e,t['zc']-t['d']/2-(t['apron'] if e else 0)-e,t['x']+t['w']/2+e,t['zc']+t['d']/2+e).union(box(t['x']-t['stairs']/2-e,t['zc'],t['x']+t['stairs']/2+e,t['zc']+t['d']/2+1.6*t['steps']+e))
def big(g): return max(getattr(g,'geoms',[g]),key=lambda p:p.area)
def astar(src,dst,block,b,clr):
    st=4;W,Hh=int((b[2]-b[0])/st)+1,int((b[3]-b[1])/st)+1;memo={}
    def c(u):
        if u not in memo: memo[u]=block.distance(Point(b[0]+u[0]*st,b[1]+u[1]*st))
        return memo[u]
    g=lambda p:(round((p[0]-b[0])/st),round((p[1]-b[1])/st));s,e=g(src),g(dst);q=[(0,s)];d={s:0};pr={}
    while q:
        _,u=heapq.heappop(q)
        if u==e: break
        for dx in(-1,0,1):
            for dz in(-1,0,1):
                v=(u[0]+dx,u[1]+dz)
                if not(dx or dz) or not(0<=v[0]<W and 0<=v[1]<Hh): continue
                k=c(v)
                if k<clr and v!=e and np.hypot(v[0]-s[0],v[1]-s[1])>6: continue
                n=d[u]+np.hypot(dx,dz)*(1+max(0,20-k)*.12)
                if n<d.get(v,1e9): d[v]=n;pr[v]=u;heapq.heappush(q,(n+np.hypot(v[0]-e[0],v[1]-e[1]),v))
    assert e in d,('no way',src,dst)
    p=[e]
    while p[-1]!=s: p.append(pr[p[-1]])
    p=[(b[0]+u[0]*st,b[1]+u[1]*st) for u in p[::-1]];return LineString([src]+p[1:-1]+[dst]).simplify(5)
for mid in OPEN:
    random.seed(int(mid[1:])+4);g=MID[mid];T=[t for t in TR if t['middle']==mid];small=mid=='M050'
    raw=big(g.buffer(7).difference(HU.buffer(9)).difference(RU.buffer(15)).difference(WU.buffer(4)).buffer(-21).buffer(21,join_style=2,mitre_limit=1.6))
    pts=[np.array(p) for p in Polygon(raw.simplify(1.5).exterior).exterior.coords[:-1]];keepout=unary_union([foot(t,4) for t in T])
    def fine(z,e):
        return Polygon(z).is_valid and e.distance(HU)>4.3 and e.distance(RU)>8 and not e.intersects(keepout)
    while len(pts)>5:   # drop the corner that changes the least, as long as the wall stays clear of houses and temples
        c=[]
        for i in range(len(pts)):
            p,q,r=pts[i-1],pts[i],pts[(i+1)%len(pts)];ar=abs((q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0]))/2;short=min(np.hypot(*(p-q)),np.hypot(*(q-r)))<26
            if ar<(1100 if short else 480): c.append((ar,i))
        for ar,i in sorted(c):
            if fine(pts[:i]+pts[i+1:],LineString([pts[i-1],pts[(i+1)%len(pts)]])): pts=pts[:i]+pts[i+1:];break
        else: break
    C=Polygon(pts)
    ob=unary_union([foot(t) for t in T]);b=(g.bounds[0]-80,g.bounds[1]-80,g.bounds[2]+80,g.bounds[3]+80);block=unary_union([HU,WU,ob])
    paths=[];plaza=[]
    for t in T:
        zf=t['zc']+t['d']/2+1.6*t['steps'];pz=(t['x'],zf+(13 if not small else 8),t['stairs']+26 if not small else 30,26 if not small else 16);plaza.append(pz)
    P=[[pz[0]-pz[2]/2,pz[1],pz[0]+pz[2]/2,pz[1],pz[3]] for pz in plaza]
    if len(T)==1 and not small:   # a ring round the temple
        t=T[0];x0,x1=t['x']-t['w']/2-16,t['x']+t['w']/2+16;z0,z1=t['zc']-t['d']/2-t['apron']-13,plaza[0][1]
        hw=plaza[0][2]/2;P+=[[x0-PW/2,z0,x1+PW/2,z0,PW],[x0,z0+PW/2,x0,z1+PW/2,PW],[x1,z0+PW/2,x1,z1+PW/2,PW],[x0+PW/2,z1,t['x']-hw,z1,PW],[t['x']+hw,z1,x1-PW/2,z1,PW]];joins=[(x0,z0),(x1,z0),(x0,z1),(x1,z1),(x0,(z0+z1)/2),(x1,(z0+z1)/2),(t['x'],z0)]
    else: joins=[(p[0]+s*p[2]/2,p[1]) for p in plaza for s in(-1,1)]
    base=len(P);gates=[]
    for o in OPEN[mid]:
        j=min(joins,key=lambda q:np.hypot(q[0]-o[0],q[1]-o[1]));l=astar(o,j,block,b,8.5);c=list(l.coords)
        P+=[[*c[i],*c[i+1],PW] for i in range(len(c)-1)];gates.append(l)
    if len(T)>1:
        a,bb=sorted(T,key=lambda t:t['x']);pa=[p for p in plaza if p[0]==a['x']][0];pb=[p for p in plaza if p[0]==bb['x']][0];c=list(astar((pa[0]+pa[2]/2,pa[1]),(pb[0]-pb[2]/2,pb[1]),block,b,8.5).coords);P+=[[*c[i],*c[i+1],PW] for i in range(len(c)-1)]
    seg=[LineString([p[:2],p[2:4]]).buffer(p[4]/2,cap_style=2) for p in P];joint=[p[k:k+2] for p in P[base:] for k in(0,2)];J=[];
    for q in joint:
        if all(np.hypot(q[0]-r[0],q[1]-r[1])>2 for r in J): J.append(q)
    PU2=unary_union(seg+[Point(q).buffer(PW/2) for q in J])
    # walls with pillars
    walls=[];pill=[];ext=[np.array(p) for p in C.exterior.coords[:-1]];wl=[];gz=unary_union([l.buffer(16.5) for l in gates])
    if not small:
        rest=LineString(C.exterior).difference(gz);rest=list(getattr(rest,'geoms',[rest]))
        if len(rest)>1:
            import shapely.ops as so
            m=so.linemerge(rest);rest=list(getattr(m,'geoms',[m]))
        for ln in rest:
            c=[np.array(p) for p in ln.coords]
            if ln.length<30: continue
            for i,p in enumerate(c):
                if 0<i<len(c)-1:
                    u,v=c[i]-c[i-1],c[i+1]-c[i];a=abs((math.degrees(math.atan2(*v)-math.atan2(*u))+180)%360-180)
                    if a<4: continue
                if all(np.hypot(*(p-r[0]))>5 for r in pill): pill.append((p,))
            for p,q in zip(c,c[1:]):
                L=np.hypot(*(q-p));u=(q-p)/L;e0=e1=2.6;free=L-e0-e1
                if free<5: continue
                n1=int(free//16);best=None
                for a in range(n1+2):
                    for bn in range(3):
                        if a+bn and .8<=free/(16*a+8*bn)<=1.2:
                            k=(bn+abs(1-free/(16*a+8*bn))*3,a,bn)
                            if best is None or k<best: best=k
                if best is None: best=(0,0,1)
                _,a,bn=best;s=free/(16*a+8*bn);at=e0
                for v,w in [(1,16)]*a+[(2,8)]*bn:
                    m=p+u*(at+w*s/2);h=max((Y(*(m+u*k*w*s/2)),) for k in(-1,1))[0];walls.append([v,*m,h,*u,s]);wl.append(LineString([m-u*w*s/2,m+u*w*s/2]).buffer(3.2,cap_style=2));at+=w*s
        for (p,) in pill:
            near=[w for w in walls if np.hypot(w[1]-p[0],w[2]-p[1])<16];w=min(near or walls,key=lambda w:np.hypot(w[1]-p[0],w[2]-p[1]));walls.append([3,*p,max([Y(*p)]+[q[3] for q in near]),*w[4:6],1]);wl.append(Point(p).buffer(3.85))
    WL=unary_union(wl) if wl else Polygon();inner=C.buffer(-6.5) if not small else g.buffer(-3)
    # beds, zen garden, pond, trees, rocks, lamps
    room=inner.difference(PU2.buffer(2.5)).difference(unary_union([foot(t,2.5) for t in T])).difference(gz)
    beds=[];zen=[];pond=[];trees=[];rocks=[];bush=[]
    def spots(r,n=1500):
        a=room.buffer(-r)
        if a.is_empty: return
        bb=a.bounds
        for _ in range(n):
            p=Point(random.uniform(bb[0],bb[2]),random.uniform(bb[1],bb[3]))
            if a.contains(p): yield p
    if not small:
        for t in T[:1]:
            c=[(p.distance(Point(t['x'],t['zc']+t['d']/2+30)),p.x,p.y,w,l) for w,l in((44,30),(30,44),(36,26),(26,36)) for p in spots(13,500) if room.contains(box(p.x-w/2-1,p.y-l/2-1,p.x+w/2+1,p.y+l/2+1))]
            if c:
                _,x,z,w,l=min(c,key=lambda q:q[0]-q[3]*q[4]*.05);zen.append([x,z,w,l]);room=room.difference(box(x-w/2-5,z-l/2-5,x+w/2+5,z+l/2+5));rocks+=[[x-w*.22,z-l*.12,6,5,4.5,20],[x-w*.08,z+l*.05,3.6,2.6,3,70],[x+w*.24,z+l*.18,4.4,3.4,4,130]]
        if mid!='M011':
            c=sorted(((-room.boundary.distance(p),p.x,p.y) for p in spots(15)))
            if c: d,x,z=c[0];r=min(-d-3,19);pond.append([x,z,r]);room=room.difference(Point(x,z).buffer(r+6));rocks+=[[x+math.cos(a)*(r+.5),z+math.sin(a)*(r+.5),*s] for a,s in((.6,(5,4,4,30)),(1.0,(3,2.4,3,80)),(3.7,(4.5,3.2,3.6,10)),(5.2,(3,2.6,2.6,50)))]
    kinds=['Pine_Tree','Maple_Tree','Sakura_Tree_B'];k=0;limit=dict(M001=17,M011=12,M022=14,M050=2)[mid]
    for r in ((17,14,11,8) if not small else (6,5)):
        for p in spots(r):
            if len(beds)>=limit: break
            if not room.buffer(-r).contains(p): continue
            beds.append([p.x,p.y,r]);room=room.difference(p.buffer(r+7))
            if r>=8:
                trees.append([kinds[k%3],p.x+r*.15,p.y-r*.1,round(random.uniform(.75,.95) if r>=11 else .6,2),random.randint(0,359)]);k+=1
                a=random.uniform(0,6.28);rocks.append([p.x+math.cos(a)*r*.62,p.y+math.sin(a)*r*.62,r*.28,r*.2,r*.24,random.randint(0,90)])
                for j in(1.7,2.5,4.0)[:3 if r>10 else 1]: bush.append([p.x+math.cos(a+j)*r*.66,p.y+math.sin(a+j)*r*.66,round(random.uniform(.15,.22)*r+1,1)])
            else: bush+=[[p.x,p.y,2.6],[p.x+2.8,p.y+1.5,1.8]]
    solid=unary_union([ob,WL,HU]+[Point(q[:2]).buffer(q[2]) for q in beds+pond]+[box(q[0]-q[2]/2,q[1]-q[3]/2,q[0]+q[2]/2,q[1]+q[3]/2) for q in zen]);lamps=[]
    B=PU2.buffer(2.2)
    for ring in [B.exterior]+list(B.interiors):
        for s in np.arange(10,ring.length,34):
            p=ring.interpolate(s);q=ring.interpolate(s+1);n=np.array([-(q.y-p.y),q.x-p.x]);n/=np.hypot(*n)
            if PU2.distance(Point(p.x+n[0],p.y+n[1]))>PU2.distance(p): n=-n
            if C.contains(p) and solid.distance(p)>2 and not gz.contains(p) and all(np.hypot(p.x-l[0],p.y-l[1])>32 for l in lamps): lamps.append([p.x,p.y,*n])
    E=PU2.simplify(.8);edge=[]
    for ring in [E.exterior]+list(E.interiors):
        ln=ring.difference(unary_union([ob.buffer(.5),RU.buffer(1),HU.buffer(2)]))
        for q in getattr(ln,'geoms',[ln]):
            for a,b2 in zip(q.coords,list(q.coords)[1:]):
                if np.hypot(a[0]-b2[0],a[1]-b2[1])>1: edge.append([*a,*b2])
    rd=lambda v:[x if isinstance(x,(str,int)) and not isinstance(x,bool) else round(float(x),3) for x in v]
    c=dict(middle=mid,walls=[rd(w) for w in walls],paths=[rd([*p,.13 if i<base else (.11 if (i-base)%2 else .09)]) for i,p in enumerate(P)],joints=[rd([*q,PW/2]) for q in J],edges=[rd(e) for e in edge],beds=[rd(v) for v in beds],pond=[rd(v) for v in pond],zen=[rd(v) for v in zen],trees=[rd(v) for v in trees],rocks=[rd(v) for v in rocks],bushes=[rd(v) for v in bush],lamps=[rd(v) for v in lamps]);out.append(c)
    [m for m in N['middles'] if m['id']==mid][0]['trees']=[]
    lanes=unary_union([l.buffer(13) for l in gates])
    print(mid,'sections',[sum(w[0]==v for w in walls) for v in(1,2,3)],'stretch',(round(min(w[6] for w in walls),2),round(max(w[6] for w in walls),2)) if walls else '','wall-house',round(WL.distance(HU),2) if wl else '','wall-road',round(WL.distance(RU),1) if wl else '','way in blocked',round(lanes.intersection(WL).area,1),'house',round(unary_union([l.buffer(11) for l in gates]).intersection(HU).area,1),'path under house',round(PU2.intersection(HU).area,1),'beds',len(beds),'zen',len(zen),'pond',pond,'trees',len(trees),'lamps',len(lamps),'edges',len(edge),'paths',len(P))
N['courts']=out;N['version']='v5.4'
json.dump(N,open('kirigaoka_buildings.json','w'),separators=(',',':'))
# quick plan
import cv2
for c in out:
    b=MID[c['middle']].bounds;S=2.0;x0,z0=b[0]-60,b[1]-60;im=np.full((int((b[3]-b[1]+120)*S),int((b[2]-b[0]+120)*S),3),235,np.uint8);p=lambda x,z:(int((x-x0)*S),int((z-z0)*S))
    def poly(g,col):
        for q in getattr(g,'geoms',[g]):
            if q.geom_type=='Polygon' and not q.is_empty: cv2.fillPoly(im,[np.array([p(*v) for v in r.coords]) for r in [q.exterior]+list(q.interiors)],col,cv2.LINE_AA)
    poly(MID[c['middle']],(185,200,210));poly(RU,(80,75,70));poly(HU,(110,140,190))
    for q in c['paths']: poly(LineString([q[:2],q[2:4]]).buffer(q[4]/2,cap_style=2),(140,145,145))
    for q in c['joints']: cv2.circle(im,p(*q[:2]),int(q[2]*S),(140,145,145),-1)
    for t in TR:
        if t['middle']==c['middle']: poly(foot(t),(60,50,170))
    for q in c['beds']: cv2.circle(im,p(*q[:2]),int(q[2]*S),(90,160,100),-1)
    for q in c['pond']: cv2.circle(im,p(*q[:2]),int(q[2]*S),(200,150,80),-1)
    for q in c['zen']: cv2.rectangle(im,p(q[0]-q[2]/2,q[1]-q[3]/2),p(q[0]+q[2]/2,q[1]+q[3]/2),(230,240,245),-1)
    for w in c['walls']:
        L={1:16,2:8,3:7.7}[w[0]]*w[6]/2;a=np.array(w[1:3]);u=np.array(w[4:6]);cv2.line(im,p(*(a-u*L)),p(*(a+u*L)),(160,70,30) if w[0]<3 else (20,20,220),12 if w[0]<3 else 15)
    for l in c['lamps']: cv2.circle(im,p(*l[:2]),4,(0,200,255),-1)
    cv2.imwrite(f'/tmp/court_{c["middle"]}.png',im)

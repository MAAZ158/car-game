# Lanes between the Shinbaya buildings: one drive-through per block, from entrance to entrance, clear of every building
import json,math,heapq,numpy as np,cv2
from shapely.geometry import Polygon,Point,LineString,box
from shapely.ops import unary_union
G='/home/claude/car-game/Assets/City/Map/Data/'
D=json.load(open(G+'shinbaya_buildings.json'));R={r['id']:r for r in json.load(open(G+'roads.json'))['roads']};M=json.load(open(G+'markers.json'))
hm=cv2.imread(G+'heightmap_16bit.png',-1).astype(float)/65535*1000-40
def H(x,z):
    u,v=(x+4750)/4,(z+4750)/4;i,j=int(u),int(v);a,b=u-i,v-j
    return float((hm[j,i]*(1-a)+hm[j,i+1]*a)*(1-b)+(hm[j+1,i]*(1-a)+hm[j+1,i+1]*a)*b)
ln=lambda r:LineString([(p[0],p[2]) for p in r['points']]+([(r['points'][0][0],r['points'][0][2])] if r['closed'] else []))
def rect(c,f,w,d): r=np.array([-f[1],f[0]]);return Polygon([c+r*a*w/2+f*b*d/2 for a,b in((-1,-1),(1,-1),(1,1),(-1,1))])
loop=Polygon(ln(R['sb_ring']).coords);SW=lambda w:12 if w>=64 else 9 if w>=48 else 5
gr=[r for r in R.values() if r['mode'] not in('elevated','tunnel') and ln(r).intersects(loop.buffer(30))]
paved=unary_union([ln(r).buffer(r['width']/2) for r in gr]);walk=unary_union([ln(r).buffer(r['width']/2+SW(r['width']),join_style='mitre',mitre_limit=2) for r in gr])
lots=[]
for p in M['dealership_plots']:
    if p['district']=='Shinbaya': c=np.array([p['pos'][0],p['pos'][2]]);f=np.array([p['look'][0],p['look'][2]]);f/=np.hypot(*f);lots.append(rect(c+f*12,f,122,150))
lots=unary_union(lots);C=np.array(D['centre']);C2=C
plaza=box(C[0]-112,C[1]-112,C[0]+112,C[1]+112)
SKIP={(770,6),(1290,2477)}
bl=[]
for b in D['buildings']:
    if any(abs(b[1]-x)<6 and abs(b[3]-z)<6 for x,z in SKIP): continue
    w,d=D['kit'][b[0]][:2];f=np.array(b[4:6],float);f/=np.hypot(*f);bl.append(rect(np.array([b[1],b[3]]),f,w,d))
L=D['landmark'];f=np.array([L['fx'],L['fz']]);f/=np.hypot(*f);c=np.array([L['x'],L['z']]);r=np.array([-f[1],f[0]])
legs=[rect(c+r*a*48+f*b*48,f,40,40) for a in(-1,1) for b in(-1,1)]
if '--first' not in __import__('sys').argv:
    P0=json.load(open('drop.json'));bl=[u for u in bl if min([math.hypot(u.centroid.x-x,u.centroid.y-z) for x,z in P0] or [9])>2]
A=unary_union(bl+legs)
raw=loop.difference(walk).difference(lots).difference(plaza);B=[g for g in raw.geoms if g.area>900]
gates=[Polygon(p) for p in D['paths']]
S=2.0;out=[];W=20;bad=[];DROP={78,93,94};spots={}
def profile(p,ymax=.10):                                    # street heights at both ends, gentle grade, as near to the ground as possible
    l=LineString(p);n=int(l.length/8);d=l.length/n;q=[l.interpolate(k*d).coords[0] for k in range(n+1)];t=np.array([H(*v) for v in q]);y=np.convolve(np.pad(t,3,'edge'),np.ones(7)/7,'valid');y[0],y[-1]=t[0],t[-1]
    for _ in range(600):
        for i in range(1,n): y[i]=min(max(y[i],y[i-1]-ymax*d,y[i+1]-ymax*d),y[i-1]+ymax*d,y[i+1]+ymax*d)
    return q,y,t
for bi,b in enumerate(B):
    q=[g for g in gates if b.buffer(3).contains(g.centroid)]
    if not q or bi in DROP: continue
    x0,z0,x1,z1=[v+s for v,s in zip(b.bounds,(-40,-40,40,40))];n,m=int((x1-x0)/S)+1,int((z1-z0)/S)+1
    im=np.zeros((m,n),np.uint8);T=lambda g:np.int32([[(x-x0)/S,(z-z0)/S] for x,z in g.exterior.coords])
    cv2.fillPoly(im,[T(b)],1)
    for g in q: cv2.fillPoly(im,[T(g.buffer(1))],1)
    for u in bl+legs:
        if u.intersects(b): cv2.fillPoly(im,[T(u)],0)
    dt=cv2.distanceTransform(im,cv2.DIST_L2,5)*S
    j=np.unravel_index(dt.argmax(),dt.shape);spots[bi]=(round(float(dt.max())),round(x0+j[1]*S),round(z0+j[0]*S))
    ends=[]
    for g in q:
        k=np.array(g.exterior.coords)[:4];ou,inn=(k[2]+k[3])/2,(k[0]+k[1])/2
        if paved.distance(Point(ou))>paved.distance(Point(inn)): ou,inn=inn,ou
        ends.append((ou,inn))
    if len(ends)!=2: bad.append((bi,'gates',len(ends)));continue
    cell=lambda p:(int((p[1]-z0)/S),int((p[0]-x0)/S));s,t=cell(ends[0][1]),cell(ends[1][1])
    pen=1+60/np.maximum(dt,1)**1.5+(dt<13)*400;cost={s:0};prev={};h=[(0,s)]
    while h:
        d,u=heapq.heappop(h)
        if u==t: break
        if d>cost[u]: continue
        for a in(-1,0,1):
            for e in(-1,0,1):
                v=(u[0]+a,u[1]+e)
                if v==u or not(0<=v[0]<m and 0<=v[1]<n) or im[v]==0: continue
                nd=d+math.hypot(a,e)*pen[v]
                if nd<cost.get(v,1e18): cost[v]=nd;prev[v]=u;heapq.heappush(h,(nd,v))
    if t not in cost: bad.append((bi,'no way',0));continue
    P=[t]
    while P[-1]!=s: P.append(prev[P[-1]])
    P=[(x0+c*S,z0+r_*S) for r_,c in P[::-1]]
    obs=unary_union([u for u in bl+legs if u.intersects(b.buffer(30))]).union(b.buffer(1).boundary.difference(unary_union([g.buffer(4) for g in q])).buffer(.1))
    l=LineString(P)
    full=LineString([ends[0][0],ends[0][1],*[p for p in P[4:-4]],ends[1][1],ends[1][0]])
    nn=max(12,int(full.length/8));pts=np.array([full.interpolate(k/nn,normalized=True).coords[0] for k in range(nn+1)]);fixn=2
    for it in range(1500):                                  # even, smooth bends, never closer than 13 to anything
        new=pts.copy();new[fixn:-fixn]+=.45*((pts[fixn-1:-fixn-1]+pts[fixn+1:len(pts)-fixn+1])/2-pts[fixn:-fixn])
        if it%3==0:
            lap=new[:-2]-2*new[1:-1]+new[2:];new[fixn:-fixn]+=.0*lap[fixn-1:-fixn+1]
        for i in range(fixn,len(pts)-fixn):
            a0,a1=cell(new[i]),cell(pts[i])
            if dt[a0]>=12.6 or dt[a0]>=dt[a1]: pts[i]=new[i]
    # out over the pavement to the street
    def reach(o,i):
        u=(o-i)/np.hypot(*(o-i))
        for v in np.arange(0,40,.5):
            if paved.contains(Point(o+u*(v+1))): return o+u*(v+2)
        return None
    e0,e1=reach(*ends[0]),reach(*ends[1])
    if e0 is None or e1 is None: bad.append((bi,'street',0));continue
    pts=np.vstack([e0,pts,e1]);
    for step in (40,30,24):                                 # round what is left of sharp bends: coarse points, corners cut three times
        q_=LineString(pts);k_=max(3,round(q_.length/step));z=np.array([q_.interpolate(v/k_,normalized=True).coords[0] for v in range(k_+1)])
        for _ in range(3): z=np.vstack([z[:1],np.stack([z[:-1]*.75+z[1:]*.25,z[:-1]*.25+z[1:]*.75],1).reshape(-1,2),z[-1:]])
        if LineString(z).distance(A)>=min(10.6,q_.distance(A)-.3): pts=z;break
    l=LineString(pts).simplify(.15);clear=l.distance(A)
    seg=np.array([l.interpolate(v).coords[0] for v in np.arange(0,l.length,8)]);_,y,t_=profile(pts);gra=np.abs(np.diff(y)).max()/8;dev=np.abs(y-t_).max()
    # tightest turn
    a=np.array([l.interpolate(v).coords[0] for v in np.arange(0,l.length,10)]);tu=0
    for i in range(1,len(a)-1):
        u,v=a[i]-a[i-1],a[i+1]-a[i];tu=max(tu,abs(math.degrees(math.atan2(u[0]*v[1]-u[1]*v[0],u@v))))
    out.append(dict(b=bi,p=[[round(float(x),1),round(float(z),1)] for x,z in l.coords],len=round(l.length),clear=round(clear,1),grade=round(float(gra),3),dev=round(float(dev),1),r=round(10/math.radians(max(tu,.1)))))
print('blocks',len(B),'gates',len(gates),'lanes',len(out),'bad',bad);print('largest open spots',sorted(((v[0],k,v[1:]) for k,v in spots.items()),reverse=True)[:12],'cut/fill',sorted(o['dev'] for o in out)[-6:]);print('total',sum(o['len'] for o in out),'min clear',sorted(o['clear'] for o in out)[:8],'grade',sorted([o['grade'] for o in out])[-6:],'radius',sorted(o['r'] for o in out)[:12])
json.dump(out,open('lanes.json','w'))
import pickle;pickle.dump(dict(B=B,bl=bl,legs=legs,lots=lots,paved=paved,walk=walk,loop=loop,A=A),open('geo.pkl','wb'))

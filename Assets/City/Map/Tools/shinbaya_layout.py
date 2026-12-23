import json,random,numpy as np,cv2
from shapely.geometry import Polygon,Point,LineString,box
from shapely.ops import unary_union
from shapely.prepared import prep
from collections import Counter
random.seed(11)
G='/home/claude/car-game/Assets/City/Map/Data/'
R={r['id']:r for r in json.load(open(G+'roads.json'))['roads']};M=json.load(open(G+'markers.json'))
hm=cv2.imread(G+'heightmap_16bit.png',-1).astype(float)/65535*1000-40
H=lambda x,z:float(hm[int((z+4750)/4),int((x+4750)/4)])
ln=lambda r:LineString([(p[0],p[2]) for p in r['points']]+([(r['points'][0][0],r['points'][0][2])] if r['closed'] else []))
loop=Polygon(ln(R['sb_ring']).coords)
gr=[r for r in R.values() if r['mode']!='elevated' and r['mode']!='tunnel' and ln(r).intersects(loop.buffer(30))]
SW=lambda w:12 if w>=64 else 9 if w>=48 else 5            # pavement width
paved=unary_union([ln(r).buffer(r['width']/2) for r in gr]);walk=unary_union([ln(r).buffer(r['width']/2+SW(r['width']),join_style='mitre',mitre_limit=2) for r in gr])
C=np.array([M['scramble_ring']['center'][0],M['scramble_ring']['center'][2]])
decks=unary_union([ln(r).buffer(r['width']/2+7) for r in R.values() if r['mode']=='elevated']+[Point(C).buffer(248)])
plaza=box(C[0]-112,C[1]-112,C[0]+112,C[1]+112)
def rect(c,f,w,d): r=np.array([-f[1],f[0]]);return Polygon([c+r*a*w/2+f*b*d/2 for a,b in((-1,-1),(1,-1),(1,1),(-1,1))])
lots=[]
for p in M['dealership_plots']:
    if p['district']=='Shinbaya': c=np.array([p['pos'][0],p['pos'][2]]);f=np.array([p['look'][0],p['look'][2]]);f/=np.hypot(*f);lots.append(rect(c+f*12,f,122,150))
lots=unary_union(lots);keep=unary_union([decks,lots,plaza])
#            width depth height, copies allowed
KIT={'SkyTower':(110,110,560),'GlassTower':(80,80,380),'NeonTower':(64,64,280),'ScreenBlock':(110,80,170),'DepartmentStore':(130,84,120),'Office':(60,56,190),'Hotel':(46,46,150),'NeonCorner':(44,44,125),'NeonShops':(34,46,100),'SlimShops':(26,38,72),'Station':(260,96,64)}
out=[];used=[]
def free(P,gap=1.2):
    b=P.bounds
    return not any(q[0]<b[2]+gap and q[2]>b[0]-gap and q[1]<b[3]+gap and q[3]>b[1]-gap and U.distance(P)<gap for U,q in used)
def put(t,c,f,P,b):
    w,d,h=KIT[t];ys=[H(*q) for q in list(P.exterior.coords)[:4]];used.append((P,P.bounds))
    out.append(dict(t=t,x=round(float(c[0]),2),z=round(float(c[1]),2),fx=round(float(f[0]),4),fz=round(float(f[1]),4),y=round(max(ys),2),drop=round(max(ys)-min(ys),1),b=b,v=random.randrange(5)))
raw=loop.difference(walk).difference(keep).buffer(-1).buffer(1)
PR=prep(raw.buffer(.5));walkS=prep(walk.buffer(3));keepS=prep(keep.buffer(25));mainS=None
B=sorted([g for g in raw.geoms if g.area>900],key=lambda g:-g.area)
main=unary_union([ln(r) for r in gr if r['width']>=48 and r['id']!='sb_ring']);mid=[];mainS=prep(main.buffer(46))
def mix(c,wide):
    r=np.hypot(*(c-C))
    if wide:
        if r<520: return {'NeonTower':5,'GlassTower':4,'ScreenBlock':2.5,'NeonCorner':1.5,'NeonShops':1}
        if r<1000: return {'NeonTower':3,'GlassTower':2,'Office':3,'DepartmentStore':1,'NeonCorner':2,'NeonShops':3,'Hotel':1.5}
        return {'Office':3,'GlassTower':.8,'NeonTower':1,'Hotel':2,'NeonShops':4,'NeonCorner':2,'SlimShops':1}
    return {'NeonShops':5,'SlimShops':6,'NeonCorner':2,'Hotel':1.4,'Office':.5 if r>600 else .2,'NeonTower':.5 if r<800 else 0}
def turn(ring):                                             # polygon corners first, then along the edges
    q=np.array(ring.coords)[:-1];return q
# landmarks round the crossing, each facing it
def landmark(t,ang0,ang1,r0=250,r1=470):
    w,d,h=KIT[t];best=None
    for a in np.arange(ang0,ang1,2):
        u=np.array([np.cos(np.radians(a)),np.sin(np.radians(a))])
        for r in np.arange(r0+d/2,r1,5):
            for tw in (0,-10,10,-20,20,-35,35):
                v=np.radians(a+tw);f=-np.array([np.cos(v),np.sin(v)]);c=C+u*r;P=rect(c,f,w,d)
                if PR.contains(P) and free(P): s=r+abs(tw)*.6; best=min(best or (9e9,),(s,a,tuple(c),tuple(f)),key=lambda k:k[0]);break
    if best: c,f=np.array(best[2]),np.array(best[3]);put(t,c,f,rect(c,f,w,d),-1);print(t,'at',c.round(),'r',round(np.hypot(*(c-C))))
    else: print('NO SPOT',t)
# screen angle: 0 = east, 90 = south
landmark('SkyTower',10,80);landmark('Station',20,110,r1=620)
landmark('ScreenBlock',180,270);landmark('ScreenBlock',270,360);landmark('ScreenBlock',95,180);landmark('GlassTower',270,360);landmark('NeonTower',180,270);landmark('NeonTower',95,180);landmark('GlassTower',95,180);print('landmarks',flush=True)
gates=[]
for bi,b in enumerate(B):
    F=b.simplify(.8);IN=F.buffer(-50);big=IN.area;L0=F.exterior;L=L0.length;pf=prep(F.buffer(.7))
    street=lambda p:walkS.intersects(p)
    if big>9000:                                            # two ways in, far apart, not at corners
        cand=[]
        for s in np.arange(0,L,9):
            a=np.array(L0.interpolate(s).coords[0]);a0=np.array(L0.interpolate((s-32)%L).coords[0]);a1=np.array(L0.interpolate((s+32)%L).coords[0]);e=a1-a0
            if np.hypot(*e)<62 or not street(Point(a)) or keepS.intersects(Point(a)): continue
            e/=np.hypot(*e);n=np.array([-e[1],e[0]]);n=n if F.contains(Point(a+n*4)) else -n
            if IN.distance(Point(a+n*50))>12: continue
            P=rect(a+n*40,-n,30,80)
            if free(P): cand.append((a,n,P))
        best=None
        for i,p in enumerate(cand):
            for q in cand[i+1:]:
                d=np.hypot(*(p[0]-q[0]))
                if best is None or d>best[0]: best=(d,p,q)
        if best:
            for a,n,P in best[1:]: used.append((P,P.bounds));gates.append((P,bi))
    # corners, then rows
    q=list(np.array(L0.coords)[:-1]);S=[L0.project(Point(p)) for p in q]
    def attempt(s,opts,first=None):
        a=np.array(L0.interpolate(s%L).coords[0])
        if not street(Point(a)): return 0
        wide=mainS.intersects(Point(a));W=mix(a,wide);ts=[t for t in W if W[t]>0]
        order=[];w=dict(W)
        while ts: t=random.choices(ts,[w[k] for k in ts])[0];order.append(t);ts.remove(t)
        if opts: order=[t for t in opts if t in W]+[t for t in order if t not in opts]
        for t in order+['NeonCorner','NeonShops','SlimShops']:
            w_,d,h=KIT[t];e=np.array(L0.interpolate((s+w_)%L).coords[0])-a;l=np.hypot(*e)
            if l<w_*.985: continue
            e/=l;n=np.array([-e[1],e[0]]);n=n if F.contains(Point(a+e*w_/2+n*4)) else -n
            for inn in (0,1.5,4):
                c=a+e*w_/2+n*(d/2+inn);P=rect(c,-n,w_,d)
                if pf.contains(P) and free(P): put(t,c,-n,P,bi);return w_+1.6
        return 0
    s=0
    while s<L: g=attempt(s,None);s+=g if g else 3
    rest=F.buffer(-3).difference(unary_union([U.buffer(3) for U,_ in used])).buffer(-13).buffer(13)
    for g in getattr(rest,'geoms',[rest]):
        if g.area>1500: mid.append((g,bi))
# big middles with no use: taller towers in second row, facing the nearest street
second=0
fill=[]
for g,bi in mid:
    T=g.buffer(-2);
    if T.area>26000:
        for _ in range(200):
            x0,z0,x1,z1=T.bounds;c=np.array([random.uniform(x0,x1),random.uniform(z0,z1)])
            if not T.contains(Point(c)): continue
            t=random.choice(['GlassTower','NeonTower','Office']);w,d,h=KIT[t];k=min(out,key=lambda o:(o['x']-c[0])**2+(o['z']-c[1])**2);f=np.array([k['fx'],k['fz']]);P=rect(c,f,w,d)
            if T.contains(P.buffer(14)) and free(P,34): put(t,c,f,P,bi);second+=1
print('blocks',len(B),'buildings',len(out),Counter(o['t'] for o in out),'second row',second,'gates',len(gates),'middles',len(mid),round(sum(g.area for g,_ in mid)))
X=[(U,o) for (U,_),o in zip([u for u in used if not any(u[0] is g[0] for g in gates)],out)]
A=unary_union([U for U,_ in X]);print('overlap',round(sum(U.area for U,_ in X)-A.area,1),'on road',round(A.intersection(paved).area,1),'under decks',round(A.intersection(decks).area,1),'on lots',round(A.intersection(lots).area,1),'drop max/median',max(o['drop'] for o in out),np.median([o['drop'] for o in out]))
fr=0;tot=0
front=unary_union([U.buffer(16) for U,_ in X])
for b in B:
    t=b.exterior.difference(b.exterior.interpolate(0).buffer(0));tot+=t.length;fr+=t.intersection(front).length
print('street front filled %.0f%%'%(100*fr/tot))
co=lambda g:[[round(x,1),round(z,1)] for x,z in g.exterior.coords]
json.dump(dict(b=out,kit=KIT,mid=[co(g.simplify(2)) for g,_ in mid],gates=[co(P) for P,_ in gates],center=C.tolist(),
 roads=[dict(id=r['id'],w=r['width'],m=r['mode'],c=r['closed'],p=[[round(v,1) for v in p] for p in r['points']]) for r in R.values() if ln(r).intersects(loop.buffer(260))],
 pillars=M['scramble_ring']['pillar_spots'],lots=[co(g) for g in lots.geoms],
 ter=[[round(H(x,z),1) for x in range(300,3740,16)] for z in range(-640,2860,16)]),open('lay.json','w'))
# plan picture
S=.62;x0,z0=520,-420;im=np.full((int(3060*S),int(3000*S),3),(232,232,228),np.uint8);T=lambda g:np.int32([[(x-x0)*S*8,(z-z0)*S*8] for x,z in g.exterior.coords])
def fl(g,c,a=1):
    for q in getattr(g,'geoms',[g]):
        if q.geom_type=='Polygon':
            cv2.fillPoly(im,[T(q)]+[np.int32([[(x-x0)*S*8,(z-z0)*S*8] for x,z in h.coords]) for h in q.interiors],c,cv2.LINE_AA,3)
COL={'SkyTower':(190,40,120),'GlassTower':(205,140,40),'NeonTower':(200,60,200),'ScreenBlock':(60,60,225),'DepartmentStore':(60,150,235),'Office':(150,120,95),'Hotel':(90,170,90),'NeonCorner':(80,200,240),'NeonShops':(150,120,240),'SlimShops':(190,175,245),'Station':(60,60,60)}
fl(walk,(205,205,202));fl(paved,(92,88,84))
for g,_ in mid: fl(g,(190,222,196))
for P,_ in gates: fl(P,(190,222,196))
fl(lots,(214,190,150))
for U,o in X: fl(U,COL[o['t']]);cv2.polylines(im,[T(U)],True,(60,60,60),1,cv2.LINE_AA,3)
ov=im.copy();dk=[ln(r).buffer(r['width']/2) for r in R.values() if r['mode']=='elevated'];im2=im;im=ov;fl(unary_union(dk),(70,170,250));im=cv2.addWeighted(ov,.55,im2,.45,0)
cv2.imwrite('plan0.png',im);json.dump({k:v[::-1] for k,v in COL.items()},open('col.json','w'))

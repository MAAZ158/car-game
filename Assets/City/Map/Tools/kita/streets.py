# Kita, step 3: pavements, lines, crossings and lamps for the streets that were there before; writes Data/kita_streets.json
from kbase import *
import pickle,os
import mapbox_earcut as ear
from shapely.ops import substring
K=pickle.load(open('kg.pkl','rb'));AS,SA,opn=K['AS'],K['SA'],K['opn'];g0=json.load(open(D+'kita_ground.json'));B=json.load(open(D+'kita_buildings.json'))
AREA=box(-2110,-1080,-940,-20);W=12
RD={i:(line[i],gl[i]['width']) for i in ex if i!='alley_k1'}
TUNP=unary_union([LineString([(t[0],t[1]),(t[3],t[4])]).buffer(18.4) for t in g0['tunnel']]).union(LineString([(p[0],p[1]) for p in g0['streets'][-1]['p']]).buffer(18.4))
YA=unary_union([box(*y[:4]) for y in g0['yards']]);ARC=box(*g0['yards'][6][:4]);assert abs(ARC.bounds[0]+1597)<1
LN=unary_union([a.buffer(.6) for a in AS.values()]+[LineString([(p[0],p[1]) for p in s['p']]).buffer(s['w']/2+.6,cap_style=2) for s in g0['streets'] if not s.get('t')])
DEAL=box(-1772,-797,-1643,-666)
band=EX.buffer(W,join_style=2,mitre_limit=2).union(ARC.buffer(9,join_style=2).intersection(EX.buffer(24))).difference(unary_union([EX,LN,TUNP,YA,DEAL])).intersection(AREA)
# only the side that belongs to Kita
quarter=box(-2095,-1003,-985,-66);INNER=unary_union([Polygon(q.exterior) for q in quarter.difference(EX).geoms if q.area>9000]) if hasattr(quarter.difference(EX),'geoms') else quarter
band=band.intersection(INNER);band=unary_union([q for q in getattr(band,'geoms',[band]) if q.area>12])
edge=EX.boundary
def ref(x,z): # a point on the asphalt beside this one: gives the height
    p=edge.interpolate(edge.project(Point(x,z)));d=math.hypot(p.x-x,p.y-z)
    if d<.05:
        i=min(RD,key=lambda k:RD[k][0].distance(p));c=RD[i][0].interpolate(RD[i][0].project(p));m=math.hypot(c.x-p.x,c.y-p.y);return p.x+(c.x-p.x)/m*2,p.y+(c.y-p.y)/m*2
    return p.x+(p.x-x)/d*2,p.y+(p.y-z)/d*2
from shapely.prepared import prep
big=prep(band.buffer(.12));used=[]
slabs=[];left=band
def off(l,s,o):
    a,b=l.interpolate(max(s-1,0)),l.interpolate(min(s+1,l.length));n=math.hypot(b.x-a.x,b.y-a.y);p=l.interpolate(s);return p.x-(b.y-a.y)/n*o,p.y+(b.x-a.x)/n*o
r2=lambda v:round(v,2)
for i,(l,w) in RD.items():
    for sd in(1,-1):
        s=0
        while s<l.length-6:
            for L_ in(24,12,6):
                if s+L_>l.length: continue
                a,b=off(l,s,sd*w/2),off(l,s+L_,sd*w/2);c,d=off(l,s+L_,sd*(w/2+W)),off(l,s,sd*(w/2+W));q=Polygon([a,b,c,d]);m=off(l,s+L_/2,sd*w/2)
                if L_>6 and math.dist(m,((a[0]+b[0])/2,(a[1]+b[1])/2))>.12: continue
                if q.is_valid and big.contains(q) and not any(math.hypot(u.centroid.x-q.centroid.x,u.centroid.y-q.centroid.y)<40 and u.intersection(q).area>.4 for u in used):
                    slabs.append([r2(a[0]),r2(a[1]),r2(b[0]),r2(b[1]),sd]);used.append(q);break
            s+=L_
left=left.difference(unary_union([u.buffer(.05) for u in used]));tris=[];print('slabs',len(slabs),flush=True)
left=left.buffer(-.15,join_style=2).buffer(.15,join_style=2)
cut=[]
for q in getattr(left,'geoms',[left]):
    b=q.bounds
    if max(b[2]-b[0],b[3]-b[1])<34: cut.append(q);continue
    n=int(max(b[2]-b[0],b[3]-b[1])//24)+1;hz=b[2]-b[0]>b[3]-b[1]
    for i_ in range(n):
        t0,t1=i_/n,(i_+1)/n;c=box(b[0]+(b[2]-b[0])*t0,b[1],b[0]+(b[2]-b[0])*t1,b[3]) if hz else box(b[0],b[1]+(b[3]-b[1])*t0,b[2],b[1]+(b[3]-b[1])*t1);p=q.intersection(c);cut+=list(getattr(p,'geoms',[p]))
for q in cut:
    if q.geom_type!='Polygon' or q.area<1.5: continue
    q=q.simplify(.25)
    rings=[list(q.exterior.coords)[:-1]]+[list(r.coords)[:-1] for r in q.interiors];v=np.array(sum(rings,[]),np.float64);ends=np.cumsum([len(r) for r in rings]).astype(np.uint32)
    ix=ear.triangulate_float64(v,ends)
    for t in ix.reshape(-1,3):
        P=[tuple(v[k]) for k in t]
        if Polygon(P).area>.4: tris.append([r2(c) for p in P for c in(*p,*ref(*p))])
# lines: white, only where no other street or lane joins
others=lambda i:unary_union([l.buffer(w/2+3) for k,(l,w) in RD.items() if k!=i]+[AS[n].buffer(1) for n in AS]+[TUNP.buffer(-4)])
lines=[];zebra=[];stops=[]
FOOT=[('kita_3',Point(-1476,-300)),('kita_2',Point(-1435,-636))]
cr=[]
def arms():
    x=RD['kita_2'][0].intersection(RD['kita_3'][0]);x=x if x.geom_type=='Point' else x.centroid
    for i,o in(('kita_2','kita_3'),('kita_3','kita_2')):
        l,w=RD[i];c=l.project(x)
        for s in(-1,1): cr.append((i,c+s*(RD[o][1]/2+W/2+3),s))
arms()
for i,p in FOOT: cr.append((i,RD[i][0].project(p),0))
for i,s,arm in cr:
    l,w=RD[i]
    for o in np.arange(-w/2+4,w/2-3,5): a,b=off(l,s-5,o),off(l,s+5,o);zebra.append([r2(v) for v in(*a,*b)]+[2.6])
    for k in((arm,) if arm else (-1,1)):
        o0,o1=(1,w/2-3)
        # stop line on the left half seen by who drives towards the crossing, as in Shinbaya
        a,b=off(l,s+k*8.5,k*1.2),off(l,s+k*8.5,k*(w/2-2.6));stops.append([r2(v) for v in(*a,*b)]+[1.2])
CZ={i:unary_union([RD[i][0].interpolate(s).buffer(11) for j,s,_ in cr if j==i]) if any(j==i for j,_,_ in cr) else None for i in RD}
for i,(l,w) in RD.items():
    if w>60: continue # the arteries get their lines with the whole city
    ob=prep(others(i));VIEW=prep(AREA.intersection(box(-2095,-1040,-960,-40)))
    def run(o,step,length,width,skip):
        s=0
        while s+length<=l.length:
            a,b=off(l,s,o),off(l,s+length,o);g=LineString([a,b]);mid=l.interpolate(s+length/2)
            if VIEW.contains(g) and not skip.intersects(g) and not(CZ[i] is not None and CZ[i].distance(mid)<length/2-2): lines.append([r2(v) for v in(*a,*b)]+[width])
            s+=step
    core=prep(unary_union([q.buffer(w_/2+3) for k,(q,w_) in RD.items() if k!=i]))
    if w<60: run(0,24,10,.7,core)
    else: run(.7,18,18.1,.45,core);run(-.7,18,18.1,.45,core);run(w/4,28,10,.6,core);run(-w/4,28,10,.6,core)
    for sd in(1,-1): run(sd*(w/2-2.4),12,12.1,.6,ob)
# lamps on the pavement
DW=unary_union([LineString([y[:2],y[2:4]]).buffer(y[5]/2+3) for y in B['ways']]);lamps=[]
no=prep_=unary_union([DW,LN.buffer(7),SA.buffer(14),TUNP.buffer(5),YA.buffer(1),DEAL.buffer(2)]+[l.buffer(w/2+.5) for l,w in RD.values()])
okb=prep(band.buffer(-1.2));no=prep(no)
for i,(l,w) in RD.items():
    for sd in(1,-1):
        s=40 if sd==1 else 88
        while s<l.length-10:
            for d in(0,6,-6,12,-12,18,-18,24):
                if not 4<s+d<l.length-4: continue
                p=off(l,s+d,sd*(w/2+2.4));q=off(l,s+d,0)
                if okb.contains(Point(p)) and not no.contains(Point(p)) and all(math.dist(p,k[:2])>46 for k in lamps): lamps.append([r2(p[0]),r2(p[1]),round(math.degrees(math.atan2(p[0]-q[0],p[1]-q[1])))]);break
            s+=96
out=dict(slabs=slabs,tris=tris,lines=lines+stops,zebra=zebra,lamps=lamps);s=json.dumps(out,separators=(',',':'));open(D+'kita_streets.json','w').write(s)
print('json',len(s),{k:len(v) for k,v in out.items()},'left over area',round(left.area),'band',round(band.area))
S=1.7;im=np.full((int(1060*S),int(1170*S),3),(92,140,112),np.uint8);P_=lambda c:((np.array(c)[:,:2]-[-2110,-1080])*S).astype(int)
def dr(g_,c):
    for q in getattr(g_,'geoms',[g_]): cv2.fillPoly(im,[P_(r.coords) for r in [q.exterior]+list(q.interiors)],c)
dr(EX.intersection(AREA),(70,66,62));dr(LN,(110,110,118));dr(TUNP,(90,100,150));dr(YA,(160,180,192))
for a in slabs:
    d=math.dist(a[:2],a[2:4]);nx,nz=-(a[3]-a[1])/d*a[4]*W,(a[2]-a[0])/d*a[4]*W;q=P_([a[:2],a[2:4],(a[2]+nx,a[3]+nz),(a[0]+nx,a[1]+nz)]);cv2.fillPoly(im,[q],(180,184,186));cv2.polylines(im,[q],True,(130,130,130),1)
for t in tris: q=P_([t[0:2],t[4:6],t[8:10]]);cv2.fillPoly(im,[q],(140,200,230));cv2.polylines(im,[q],True,(90,120,150),1)
for a in lines+stops+zebra: cv2.line(im,*[tuple(P_([a[k:k+2]])[0]) for k in(0,2)],(245,245,245),max(1,int(a[4]*S)))
pk=pickle.load(open('kb.pkl','rb'))
for o in pk['OCC']: dr(o,(70,86,120))
for l_ in lamps: cv2.circle(im,tuple(P_([l_])[0]),5,(0,220,255),-1)
cv2.imwrite('/tmp/ks.png',im)

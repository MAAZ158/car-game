# N2: what stands in the courtyards and lanes of Shinbaya. Positions x, z and the direction the front looks; heights are measured in Studio
import json,math,pickle,random,numpy as np
from shapely.geometry import Polygon,Point,LineString,box
from shapely.ops import unary_union
from shapely.prepared import prep
random.seed(7);g=pickle.load(open('geo.pkl','rb'));L=json.load(open('lanes.json'));PL=json.load(open('places.json'))
A=unary_union(g['bl']+g['legs']);lane=unary_union([LineString(o['p']) for o in L]);paved=g['paved'];TR=LineString(json.load(open('train.json'))['p'])
yard={y['n']:Polygon(y['p']) for y in PL if y['k']=='yard'};S=1/.28
SIZE=dict(Shin_ParkingGarage=(150,100),Shin_ConvenienceStore=(56,40),Shin_BasketballCourt=(104,60),Shin_Capsule=(6.5,2.2),Kiri_VendingMachine=(4.5,2.6),Phone_Booth=(3.6,3.6),Street_Bench_Wood=(6,2.4),Race_TyreWall=(8.6,2.2),Road_Cone_V2=(2.2,2.2),Kiri_ParkingLamp=(1.3,3.5),Road_CurveMirror=(3.2,1.5),Kiri_WheelStop=(7,.7),Cart_Sushi=(11.8,8),Cart_Soba=(10,8.6),Cart_Oden=(11,6.8),Cart_Sweets=(11.7,5.6),Cart_IceCream=(11,7),Cart_HotDog=(11,7),Kiri_Lamp_Festival=(3,3))
for v in(1,2,3): SIZE[f'Traffic_Taxi_V{v}']=(6.1,16.5)
for v in(1,2,3,4): SIZE[f'Traffic_KeiVan_V{v}']=(5.4,12.2);SIZE['Sakura_Tree_B']=(7,7)
def rect(x,z,f,w,d):
    f=np.array(f,float);f/=np.hypot(*f);r=np.array([-f[1],f[0]]);c=np.array([x,z]);return Polygon([c+r*a*w/2+f*b*d/2 for a,b in((-1,-1),(1,-1),(1,1),(-1,1))])
items=[];used=[]
def free(q,lg=10.8,bg=1.0,ig=.8):
    return q.distance(lane)>lg and q.distance(A)>bg and all(q.distance(u)>ig for u in used) and not q.intersects(g['lots'])
def put(n,x,z,f,force=False,**k):
    q=rect(x,z,f,*SIZE[n])
    if not force and not free(q,**k): return False
    f=np.array(f,float);f/=np.hypot(*f);items.append([n,round(float(x),1),round(float(z),1),round(float(f[0]),3),round(float(f[1]),3)]);used.append(q);return True
lines=[]                                                     # painted lines: x0, z0, x1, z1
# --- parking garage: entrance towards a street, with a free apron and a drive to it
RR={r['id']:r for r in json.load(open('/home/claude/car-game/Assets/City/Map/Data/roads.json'))['roads']}
deck=unary_union([LineString([(p[0],p[2]) for p in RR[k]['points']]).buffer(RR[k]['width']/2+5) for k in('ring_cross','ring_cross_s','scr_ring')])
b57=[o for o in L if o['b']==57][0];B=g['B'][57];best=None
near=unary_union([u for u in g['bl'] if u.distance(B)<5])
for x in range(2030,2150,3):
    for z in range(1520,1640,3):
        for a in range(120,240,3):
            f=(math.cos(math.radians(a)),math.sin(math.radians(a)));q=rect(x,z,f,150,100)
            if not B.buffer(12).contains(q) or q.distance(near)<3 or q.distance(lane)<14 or q.intersects(deck) or q.distance(g['walk'])<1: continue
            for way in range(6,260,6):                       # straight drive 48 wide out of the entrance
                e=(x+f[0]*(50+way),z+f[1]*(50+way))
                if paved.contains(Point(e)): break
            else: continue
            dr=LineString([(x+f[0]*50,z+f[1]*50),e]).buffer(24,cap_style='flat')
            if dr.distance(near)<1.5: continue
            v=way-min(q.distance(near),14)*2
            if best is None or v<best[0]: best=(v,x,z,f,way,round(q.distance(near),1))
print('garage',best,'drive under deck',LineString([(best[1],best[2]),(best[1]+best[3][0]*(50+best[4]),best[2]+best[3][1]*(50+best[4]))]).intersection(deck).length if best else '')
drive=None
if best:
    _,x,z,f,way,_=best;put('Shin_ParkingGarage',x,z,f,force=True);drive=[x+f[0]*49,z+f[1]*49,x+f[0]*(50+way),z+f[1]*(50+way)];used.append(LineString([drive[:2],drive[2:]]).buffer(25,cap_style='flat'))
for y in PL:                                                 # courts: open side towards the lane
    if y['n'].startswith('Basket'):
        a=math.radians(y['a']);c=y['c'];f=(-math.sin(a),math.cos(a));p=lane.interpolate(lane.project(Point(c)));s=1 if (p.x-c[0])*f[0]+(p.y-c[1])*f[1]>0 else -1;put('Shin_BasketballCourt',*c,(f[0]*s,f[1]*s),force=True)
# --- city centre
Y=yard['City centre'];st=[y for y in PL if y['n']=='Convenience store'][0];c=st['c'];a=math.radians(st['a']);cy=Y.centroid
F=max([(-math.sin(a),math.cos(a)),(math.sin(a),-math.cos(a))],key=lambda f:(cy.x-c[0])*f[0]+(cy.y-c[1])*f[1]);put('Shin_ConvenienceStore',*c,F,force=True);R=(-F[1],F[0])
def row(name,center,f,n,gap,**k):
    r=(-f[1],f[0]);return sum(put(name,center[0]+r[0]*(i-(n-1)/2)*gap,center[1]+r[1]*(i-(n-1)/2)*gap,f,**k) for i in range(n))
used.append(rect(c[0]+F[0]*30,c[1]+F[1]*30,F,56,18))        # free in front of the shop
def ring(poly,inset,step):
    e=poly.buffer(-inset);e=max(getattr(e,'geoms',[e]),key=lambda q:q.area).exterior;o=[]
    for v in np.arange(0,e.length,step):
        p,q=e.interpolate(v),e.interpolate((v+1)%e.length);t=np.array([q.x-p.x,q.y-p.y]);t/=max(np.hypot(*t),1e-6);n=np.array([-t[1],t[0]])
        if not poly.buffer(-inset).contains(Point(p.x+n[0]*2,p.y+n[1]*2)): n=-n
        o.append((p.x,p.y,tuple(n)))
    return o
E=ring(Y,4,3);E.sort(key=lambda e:math.hypot(e[0]-c[0],e[1]-c[1]))
def cluster(names,start):                                    # side by side along the edge, looking into the yard
    n=0
    for k in names:
        for e in start:
            if put(k,*e,ig=.4): n+=1;break
    return n
mid=lambda f:sorted(ring(Y,4,1.5),key=lambda e:math.hypot(e[0]-f[0],e[1]-f[1]))
T1=(Y.bounds[0]+15,Y.bounds[3]-25);T2=(Y.bounds[2]-10,Y.bounds[3]-20);T3=(Y.bounds[0]+15,Y.bounds[1]+50)
print('vending',cluster(['Kiri_VendingMachine']*6,mid(T1)),'capsules',cluster(['Shin_Capsule']*2,mid(T1)),'booths',cluster(['Phone_Booth']*4,mid(T2)),'benches',cluster(['Street_Bench_Wood']*5,mid(T3)))
# --- night market: carts on both sides of the lane, looking at it
Y=yard['Night market'];l17=LineString([o for o in L if o['b']==17][0]['p']);kinds=['Cart_Sushi','Cart_Oden','Cart_Sweets','Cart_Soba','Cart_IceCream','Cart_HotDog'];n=0
for v in np.arange(0,l17.length,4):
    p,q=l17.interpolate(v),l17.interpolate(min(v+1,l17.length));t=np.array([q.x-p.x,q.y-p.y]);t/=max(np.hypot(*t),1e-6)
    for s in(1,-1):
        m=np.array([-t[1],t[0]])*s;x,z=p.x+m[0]*18,p.y+m[1]*18
        if Y.buffer(-5).contains(Point(x,z)) and n<12 and put(kinds[n%6],x,z,tuple(-m),ig=5): n+=1
print('carts',n,'lamps',cluster(['Kiri_Lamp_Festival']*0,[]))
m=0
for e in ring(Y,8,26): m+=put('Kiri_Lamp_Festival',*e)
k=0;bq=[]
for e in ring(Y,14,5):
    if k<8 and all(math.hypot(e[0]-q.centroid.x,e[1]-q.centroid.y)>28 for q in bq):
        if put('Street_Bench_Wood',*e,ig=2): k+=1;bq.append(used[-1])
print('market lamps',m,'benches',k)
# --- drift yard: tyre walls round the edge, two barrels to drift round
Y=yard['Drift yard'];l90=LineString([o for o in L if o['b']==90][0]['p']);n=sum(put('Race_TyreWall',*e,lg=15,ig=.15) for e in ring(Y,2.2,1));I=Y.difference(unary_union([u.buffer(28) for u in g['bl'] if u.distance(Y)<30])).buffer(-28)
i=LineString(l90).intersection(I);print('tyre walls',n,'inner',round(I.area))
for v in(.3,.7):
    if not i.is_empty:
        l_=max(getattr(i,'geoms',[i]),key=lambda q:q.length);p=l_.interpolate(v,normalized=True);items.append(['Road_Cone_V2',round(p.x,1),round(p.y,1),0,1])
# --- blossom garden
Y=yard['Blossom garden'];n=0;pts=[(x,z) for x in np.arange(Y.bounds[0],Y.bounds[2],5) for z in np.arange(Y.bounds[1],Y.bounds[3],5) if Y.buffer(-9).contains(Point(x,z)) and Point(x,z).distance(lane)>24 and Point(x,z).distance(A)>17];random.shuffle(pts);tr=[]
for p in pts:
    if n<9 and all(math.hypot(p[0]-q[0],p[1]-q[1])>33 for q in tr):
        if put('Sakura_Tree_B',*p,(math.cos(n*2),math.sin(n*2))): tr.append(p);n+=1
k=0
for q in tr:
    f=(math.cos(k),math.sin(k));k+=put('Street_Bench_Wood',q[0]+f[0]*12,q[1]+f[1]*12,f)
for e in ring(Y,6,40): put('Kiri_ParkingLamp',*e,ig=8)
print('trees',n,'benches',k)
# --- car park: rows of spaces 10 x 20
Y=yard['Car park'];l=LineString([o for o in L if o['b']==34][0]['p']);m=Y.minimum_rotated_rectangle;co=list(m.exterior.coords);bestp=None
for a in range(0,180,10):
    u=np.array([math.cos(math.radians(a)),math.sin(math.radians(a))]);w=np.array([-u[1],u[0]]);o=np.array([Y.centroid.x,Y.centroid.y]);sp=[]
    for r0,s in((-46,1),(-26,-1),(18,1),(38,-1),(82,1),(-90,-1)):
        for i in range(-16,17):
            c_=o+u*i*10+w*(r0+0);q=rect(*c_,tuple(w*s),10,20)
            if Y.buffer(-1).contains(q) and q.distance(lane)>12 and q.distance(A)>2: sp.append((c_,w*s,r0,i))
    if bestp is None or len(sp)>len(bestp[1]): bestp=(a,sp,u,w)
a,sp,u,w=bestp
for c_,f,r0,i in sp:
    for sd in(-5,5): lines.append([*(c_+u*sd-f*10),*(c_+u*sd+f*10)])
    put('Kiri_WheelStop',*(c_-f*8.2),tuple(f),ig=0)
lines=[list(map(lambda v:round(float(v),1),q)) for q in {tuple(np.round(q,0)):q for q in lines}.values()]
for j,(c_,f,r0,i) in enumerate(sp):
    if random.random()<.38: k=random.choice(['Traffic_Taxi_V1','Traffic_Taxi_V2','Traffic_Taxi_V3','Traffic_KeiVan_V1','Traffic_KeiVan_V2','Traffic_KeiVan_V3','Traffic_KeiVan_V4']);items.append([k,round(float(c_[0]),1),round(float(c_[1]),1),round(float(f[0]),3),round(float(f[1]),3)])
used+=[rect(*c_,tuple(f),10,20) for c_,f,_,_ in sp]
for e in ring(Y,3,40): put('Kiri_ParkingLamp',*e)
print('spaces',len(sp))
# --- along the lanes: lamps, vending machines, a mirror at every second mouth, and places on walls
walls=[];cl=cv=cm=0;busy=unary_union([yard[k] for k in yard])
for o in L:
    l=LineString(o['p']);last=-99;lv=-150;sd=1
    for v in np.arange(34,l.length-34,4):
        p,q=l.interpolate(v),l.interpolate(v+1);t=np.array([q.x-p.x,q.y-p.y]);t/=max(np.hypot(*t),1e-6)
        for s in(sd,-sd):
            m=np.array([-t[1],t[0]])*s;c_=np.array([p.x,p.y])
            if v-last>95 and not busy.contains(p) and put('Kiri_ParkingLamp',*(c_+m*13.2),tuple(-m),lg=10.6,bg=.4): last=v;sd=-s;cl+=1
            if v-lv>260 and not busy.contains(p):
                x=c_+m*13.6
                if free(rect(*x,tuple(-m),9.4,2.8),lg=11,bg=.5):
                    put('Kiri_VendingMachine',*(x-t*2.4),tuple(-m),lg=11,bg=.3,ig=.1);put('Kiri_VendingMachine',*(x+t*2.4),tuple(-m),lg=11,bg=.3,ig=.1);lv=v;cv+=2
    for v in np.arange(40,l.length-40,17):
        p,q=l.interpolate(v),l.interpolate(v+1);t=np.array([q.x-p.x,q.y-p.y]);t/=max(np.hypot(*t),1e-6);s=random.choice((1,-1));m=np.array([-t[1],t[0]])*s
        r=LineString([(p.x,p.y),(p.x+m[0]*26,p.y+m[1]*26)])
        if r.intersects(A) and random.random()<.8: walls.append([round(p.x,1),round(p.y,1),round(float(m[0]),3),round(float(m[1]),3),random.choice((1,1,2,3,3))])
    for v,sg in((26,1),(l.length-26,-1)):
        if (o['b']+(sg>0))%2:
            p,q=l.interpolate(v),l.interpolate(v+1);t=np.array([q.x-p.x,q.y-p.y])*sg;t/=max(np.hypot(*t),1e-6);m=np.array([-t[1],t[0]]);cm+=put('Road_CurveMirror',p.x+m[0]*12.6,p.y+m[1]*12.6,tuple(t),lg=10.6,bg=.2)
import collections
# --- roofs: water tank, cooling units, antenna, a few billboards that look at the nearest wide street
BD=json.load(open('/home/claude/car-game/Assets/City/Map/Data/shinbaya_buildings.json'));kits=BD['kit'];roofs=[];tall=[LineString([(p[0],p[2]) for p in r['points']]) for r in RR.values() if r['width']>=70]
c0=(1979,1108);nb=0;boards=[]
for m_,x,y,z,fx,fz,*_ in sorted(BD['buildings'],key=lambda b:math.hypot(b[1]-c0[0],b[3]-c0[1])):
    w,d,h=kits[m_] if m_ in kits else (0,0,0)
    if m_ in('Shin_Hotel','Shin_Office') and nb<14 and all(math.hypot(x-q[0],z-q[1])>170 for q in boards): roofs.append([round(x+fx*(d/2-9),1),round(z+fz*(d/2-9),1),fx,fz,'Shin_Billboard_V1',h]);boards.append((x,z));nb+=1
    elif m_ in('Shin_SlimShops','Shin_NeonShops','Shin_NeonCorner','Shin_Office','Shin_Hotel') and random.random()<.13:
        rx,rz=-fz,fx;k=random.choice((1,2,2,3));o=(random.random()-.5)*w*.3;roofs.append([round(x+rx*o-fx*d*.15,1),round(z+rz*o-fz*d*.15,1),fx,fz,f'Shin_RoofSet_V{k}',h])
print('roofs',collections.Counter(r[4] for r in roofs))
print('lane lamps',cl,'vending',cv,'mirrors',cm,'wall spots',len(walls),'lines',len(lines));print(collections.Counter(i[0] for i in items),len(items))
json.dump(dict(note='N2, 25 Dec 2026. items: name in CityKit, x, z, direction of the front. lines: car park. walls: look from x, z in this direction for a wall; kind 1 cooling units, 2 drain pipe, 3 posters. drive: garage entrance to the street, 48 wide',items=items,lines=lines,walls=walls,roofs=roofs,drive=[round(float(v),1) for v in drive] if drive else None),open('/home/claude/car-game/Assets/City/Map/Data/shinbaya_places.json','w'),separators=(',',':'))
pickle.dump(used,open('used.pkl','wb'))

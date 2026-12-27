# Nishi, step 2: buildings. Uses the surface and the streets of ground.py (ng.pkl); writes Data/nishi_buildings.json
import sys,json,random,math,pickle;sys.path.insert(0,'/home/claude/mid')
from base import *
import numpy as np
from shapely import affinity
from shapely.prepared import prep
random.seed(21)
G=pickle.load(open('ng.pkl','rb'));HG=G['HG'];g0=json.load(open(D+'nishi_ground.json'))
def H(x,z):
    u,v=(x+2400)/4,(z-1120)/4;i=min(max(int(u),0),268);j=min(max(int(v),0),508);a,b=u-i,v-j
    return float((HG[j,i]*(1-a)+HG[j,i+1]*a)*(1-b)+(HG[j+1,i]*(1-a)+HG[j+1,i+1]*a)*b)
AS,EX,LU,LP,RL,RP,pond,PU=[G[k] for k in('AS','EX','LU','LP','RL','RP','pond','PU')]
gl={r['id']:r for r in R}
SZ=dict(Garage=(46,36),Garage_B=(46,36),Factory=(60,31),House=(23,33),Danchi=(153.5,32.5),CarWash=(42,120),PartsMall=(135,77.4),TyreShop=(55,35),Bowling=(131,90),ParkingTower=(34,34),UsedCars=(52,31),Shop=(20,30),ModernHouse=(24,28),CornerStore=(28,28),Apartment=(46,32),OldHouse=(30,30),TempleHall=(50,42),Playground=(36,26),FoodTruck=(22,9))
# a = angle for CFrame.Angles(0, rad(a), 0); the front looks to (-sin a, -cos a)
def rect(x,z,w,d,a): return affinity.translate(affinity.rotate(box(-w/2,-d/2,w/2,d/2),-a,origin=(0,0)),x,z)
walk=unary_union([p.buffer(8.2,cap_style=2) if k.startswith(('nishi_lane_main','nishi_lane_south','nishi_middle','nishi_river')) else p.buffer(1.2) for k,p in AS.items()])
hard=unary_union([EX.buffer(13.5),walk,LU,RL.buffer(31),RP.buffer(6),pond.buffer(8),PU.buffer(3)])
park=Polygon([(-2090,2230),(-1950,2230),(-1745,2240),(-1745,2590),(-2090,2590)]);pocket=box(-1912,2860,-1752,3085)
shr=box(-1642,1880,-1541,2038);allot=box(-1842,1958,-1784,2030);ramp_=box(-1762,1240,-1680,1400)
keep=unary_union([hard,park,pocket,shr,allot,ramp_])
T=[(t[0],t[1]) for t in g0['trees']];lampP=[(l[0],l[1]) for l in g0['lamps']]
IT=[];OCC=[];YD=[]
def put(kind,x,z,a,var=0,yard=None,y=None,pad=2):
    w,d=SZ[kind];q=rect(x,z,w+pad,d+pad,a);OCC.append(q)
    fx,fz=x-math.sin(math.radians(a))*d/2,z-math.cos(math.radians(a))*d/2
    y=y if y is not None else H(fx,fz)+.12;IT.append([kind,round(x,1),round(z,1),round(y,2),round(a,1),var]);return q
def ok(q,m=0): return not q.intersects(keep) and not any(q.distance(o)<m or q.intersects(o) for o in OCC) and not any(q.buffer(3).contains(Point(p)) for p in lampP)
# --- the special places
put('CarWash',-1847,1284,0)
put('PartsMall',-1614.5,1286,180)
for k,z in enumerate((2148,2204,2262,2334,2392)): put(('Garage','Garage_B')[k%2],-2205,z,90,k%3)
put('UsedCars',-2053,2911,0);put('Bowling',-1651,2965,-90,pad=0)
put('ParkingTower',-1672,2722,180);put('ParkingTower',-1630,2722,180,1)
for x,z,a,v in((-1684,2762,-90,0),(-1682,2850,-80,1),(-1650,2872,8,2),(-1613,2866,-22,0),(-1600,2768,160,1)): put('FoodTruck',x,z,a,v,pad=0)
put('Playground',-1866,2532,0,y=H(-1866,2532)+.05)
for x,z in((-2009,1896),(-2011,1972),(-2009,2096)): put('Danchi',x,z,180)
put('TempleHall',-1604,1962,-90)
put('ParkingTower',-1575,1612,90,1)
SP_=len(IT)
# --- rows along the streets: march along both sides, zone decides what stands there
def zone(x,z):
    if x<-2140: return 'work' if z<1770 else None
    if z<1500: return 'shops'
    if z<1800: return 'work' if x<-1740 else 'mix'
    if z<2240: return 'home'
    if z>2640: return 'home2'
    return 'home'
MIX=dict(work=['Garage','Factory','Garage_B','Factory','TyreShop','Factory','Garage','House'],shops=['Factory','CornerStore','Garage_B','Shop','ModernHouse','Factory'],mix=['Factory','House','Garage','House','Apartment','CornerStore'],home=['House','ModernHouse','House','Apartment','House','CornerStore','OldHouse','House'],home2=['House','ModernHouse','Factory','House','Apartment','OldHouse'])
used={};last=[None]
def pick(zn):
    c=[k for k in MIX[zn] if k!=last[0] or random.random()<.35];k=random.choice(c)
    if k=='TyreShop' and used.get(k,0)>=3: k='Factory'
    if k=='CornerStore' and used.get(k,0)>=9: k=random.choice(['Garage_B','House']) if zn!='home' and zn!='home2' else 'House'
    if k=='Garage' and used.get('Garage_B',0)<used.get(k,0): k='Garage_B'
    return k
RW=[]
for s in g0['streets']:
    if s['c']<=1: RW.append((s['id'],s['w'],LineString([(p[0],p[1]) for p in s['p']]),s['c']))
for i in('nishi_1','nishi_2','nishi_3','central_ave','ginmon_x1','tekko_rd','alley_n1','farm_lane_s'):
    l=LineString([(a[0],a[-1]) for a in gl[i]['points']]).intersection(box(-2352,1190,-1500,3110))
    for g in getattr(l,'geoms',[l]):
        if g.length>40: RW.append((i,gl[i]['width'],g,9))
order=[0,1,9];RW.sort(key=lambda r:(0 if r[0]=='nishi_1' else 1 if r[3]==0 else 2 if r[3]==1 else 3,r[0]))
hk=prep(keep)
for rid,w,l,c in RW:
    edge=w/2+(14 if c==9 else 8.6 if c==0 else 1.6)
    if rid=='alley_n1': edge=w/2+3
    for sd in(1,-1):
        t=random.uniform(8,20)
        while t<l.length-6:
            p=l.interpolate(t);q=l.interpolate(min(t+3,l.length));dx,dz=q.x-p.x,q.y-p.y;n=math.hypot(dx,dz)
            if n<.1: break
            dx/=n;dz/=n;nx,nz=-dz*sd,dx*sd;zn=zone(p.x+nx*40,p.y+nz*40);done=False
            if zn:
                for _ in range(5):
                    k=pick(zn);W,Dp=SZ[k];c_=l.interpolate(min(t+W/2,l.length));e_=l.interpolate(min(t+W/2+3,l.length));b_=l.interpolate(max(min(t+W/2,l.length)-3,0));ux,uz=e_.x-b_.x,e_.y-b_.y;m=math.hypot(ux,uz);ux/=m;uz/=m;ex,ez=-uz*sd,ux*sd
                    sb=random.choice([2,2.5,3.5,5,8,11]) if k in('House','ModernHouse','Apartment','OldHouse','Factory') else random.uniform(2,4)
                    # front looks to the street: (-sin a, -cos a) = -(ex, ez)
                    a=math.degrees(math.atan2(ex,ez))+random.choice([0,0,random.uniform(-3,3)])
                    o=edge+sb+Dp/2;x,z=c_.x+ex*o,c_.y+ez*o;R_=rect(x,z,W+2,Dp+2,a)
                    if x>-1512 or x<-2352 or (x<-2100 and z>1770 and x<-2140): continue
                    if zone(x,z) is None or z<1212: continue
                    if ok(R_,random.choice([1.5,3,3,6])):
                        put(k,x,z,a,random.randrange(6));used[k]=used.get(k,0)+1;last[0]=k
                        # yard from the front to the edge of the street
                        fr=(x-ex*(Dp/2-.5),z-ez*(Dp/2-.5));g_=(c_.x+ex*(edge-.8 if c!=9 else edge+.2),c_.y+ez*(edge-.8 if c!=9 else edge+.2));yw=W-4 if k in('Garage','Garage_B','TyreShop','CornerStore','Shop') else min(W-4,30) if k=='Factory' else 11 if k!='Apartment' else 16
                        L_=math.hypot(fr[0]-g_[0],fr[1]-g_[1])
                        if L_>.8: YD.append([round(g_[0],2),round(g_[1],2),round(H(*g_)+.05,2),round(fr[0],2),round(fr[1],2),round(IT[-1][3]+.02,2),yw,1 if k in('Garage','Garage_B','TyreShop','Factory') else 0])
                        t+=W+random.choice([2,3,4,6,9,16,26]);done=True;break
            if not done: t+=9
n1=len(IT)
# --- second row in deep blocks: small houses and sheds behind, off any grid
free=box(-2090,1200,-1530,3085).difference(unary_union([keep]+[o.buffer(7) for o in OCC]))
for _ in range(5000):
    if len(IT)>=n1+26: break
    x,z=random.uniform(-2085,-1535),random.uniform(1210,3080);k=random.choice(['OldHouse','House','ModernHouse','OldHouse','Factory']);zn=zone(x,z)
    if zn in('work','shops') and k!='Factory': k='Factory' if random.random()<.5 else 'OldHouse'
    a=random.choice([0,90,180,270])+random.uniform(-9,9);q=rect(x,z,SZ[k][0]+4,SZ[k][1]+4,a)
    if free.contains(q) and all(q.distance(o)>8 for o in OCC): put(k,x,z,a,random.randrange(6));used[k]=used.get(k,0)+1
print('buildings',len(IT),'special',SP_,'second row',len(IT)-n1,used)
# trees of step 1 that a building would stand on
cut=[];U=unary_union([o.buffer(3) for o in OCC])
for i,t in enumerate(g0['trees']):
    if U.contains(Point(t[0],t[1])): cut.append([t[0],t[1]])
print('trees in the way',len(cut))
YU=unary_union([LineString([(y[0],y[1]),(y[3],y[4])]).buffer(y[6]/2,cap_style=2) for y in YD])
solid=unary_union([hard,U,YU.buffer(2),allot.buffer(2),ramp_])
# greenery between the houses
trees=[];pr=prep(solid)
def tr(x,z,k,s,gap):
    if pr.contains(Point(x,z)) or solid.distance(Point(x,z))<2 or any(math.hypot(x-t[0],z-t[1])<gap for t in trees) or any(math.hypot(x-t[0],z-t[1])<13 for t in T): return
    trees.append([round(x,1),round(z,1),k,round(s,2)])
for _ in range(9000):
    if len(trees)>=95: break
    x,z=random.uniform(-2345,-1535),random.uniform(1200,3085)
    if x<-2140 and not(1180<z<1770): continue
    tr(x,z,random.choice([1,1,1,1,2,3,4]),random.uniform(.42,.72),15)
for x,z,k in((-1632,2000,4),(-1636,1925,2),(-1600,2008,1),(-1570,2010,2),(-1622,1908,1),(-1590,1905,4),(-1560,1912,1),(-1640,1965,1),(-1558,1985,4),(-1613,2024,1),(-1580,2028,3)): trees.append([x,z,k,random.choice([.7,.8,.9])])
bushes=[]
for y in YD:
    if random.random()<.55 and not y[7]:
        s=random.choice([-1,1]);L_=math.hypot(y[3]-y[0],y[4]-y[1]);dx,dz=(y[3]-y[0])/L_,(y[4]-y[1])/L_
        if L_<3.5: continue
        x,z=y[0]-dz*s*(y[6]/2+3.4)+dx*L_*.55,y[1]+dx*s*(y[6]/2+3.4)+dz*L_*.55
        if not unary_union(OCC).buffer(.5).contains(Point(x,z)) and not hard.contains(Point(x,z)): bushes.append([round(x,1),round(z,1),round(random.uniform(1.6,2.6),1)])
# walls between gardens: a low block wall or hedge beside homes
walls=[]
for it,o in list(zip(IT,OCC))[SP_:]:
    if it[0] in('House','ModernHouse','OldHouse','Apartment') and random.random()<.55:
        w,d=SZ[it[0]];a=math.radians(it[4]);s=random.choice([-1,1]);X=lambda u,v:(it[1]+math.cos(a)*u+math.sin(a)*v,it[2]-math.sin(a)*u+math.cos(a)*v)
        p,q=X(s*(w/2+3.2),-d/2+2),X(s*(w/2+3.2),d/2+8);l=LineString([p,q])
        if l.buffer(1).intersects(unary_union([hard,YU,ramp_])) or any(l.buffer(1).intersects(k) for k in OCC) : continue
        walls.append([round(p[0],1),round(p[1],1),round(q[0],1),round(q[1],1),random.choice([1,1,2])])
# vending machines at house fronts
vend=[]
for it in IT[SP_:]:
    if it[0] in('CornerStore','Factory','TyreShop','Garage') and random.random()<.33 and len(vend)<16:
        w,d=SZ[it[0]];a=math.radians(it[4]);u=(w/2-3)*random.choice([-1,1])
        if it[0]=='TyreShop' or it[0]=='Garage': u=math.copysign(w/2+3.2,u)
        x,z=it[1]+math.cos(a)*u+math.sin(a)*(-d/2-2.4),it[2]-math.sin(a)*u+math.cos(a)*(-d/2-2.4)
        if not walk.contains(Point(x,z)) and not EX.buffer(2).contains(Point(x,z)) and not any(o.contains(Point(x,z)) for o in OCC): vend.append([round(x,1),round(z,1),it[3],it[4]])
# poles with wires along the narrow lanes
poles=[]
for rid,w,l,c in RW:
    if c!=1 or l.length<120: continue
    row=[];sd=random.choice([-1,1])
    for d_ in np.arange(12,l.length-8,random.uniform(58,68)):
        for sh in(0,6,-6,11,-11,16):
            t=min(max(d_+sh,4),l.length-4);p,q=l.interpolate(t),l.interpolate(t+1);nx,nz=-(q.y-p.y)*sd,(q.x-p.x)*sd;x,z=p.x+nx*(w/2+1.6),p.y+nz*(w/2+1.6);o=Point(x,z)
            if o.buffer(1).intersects(unary_union([YU,U,EX.buffer(3)])) or any(a.buffer(.8).contains(o) for k,a in AS.items()) or LU.contains(o): continue
            row.append([round(x,1),round(z,1),round(q.x-p.x,3),round(q.y-p.y,3)]);break
    if len(row)>1: poles.append(row)
# cars that stand still: vans on the used car lot and beside workshops
cars=[]
for i in range(4):
    for z in(2788,2828):
        if random.random()<.85: cars.append([-2071+i*12.5,z,0 if z<2800 else 180,random.randrange(4)])
beds=[[-1813,1965+i*8.2,48,5.4,i%4] for i in range(8)]
lp=[]
for x,z in((-1571,1949),(-1571,1975)): lp.append([x,z])
gz=1286-24.7*.9;Cx=-1719;Rr=27;zc=gz+Rr;yd_=next(i[3] for i in IT if i[0]=='PartsMall')+23*.9
rp=[(-1680,gz),(-1700,gz)]+[(Cx+Rr*math.cos(math.radians(-90-t)),zc+Rr*math.sin(math.radians(-90-t))) for t in range(0,451,15)]+[(Cx-Rr,zc+(1379-zc)*i/5) for i in range(1,6)]
S_=[0]
for a,b in zip(rp,rp[1:]): S_.append(S_[-1]+math.hypot(b[0]-a[0],b[1]-a[1]))
ye=H(*rp[-1])+.1;l0=S_[2]
ramp=[[round(p[0],2),round(p[1],2),round(yd_ if s_<=l0 else yd_+(ye-yd_)*(s_-l0)/(S_[-1]-l0),2)] for p,s_ in zip(rp,S_)];print('roof ramp',round(S_[-1]),'long, grade',round((yd_-ye)/(S_[-1]-l0)*100,1),'%, height',round(yd_-ye,1))
lights=[[-2325.6,1921],[-2264.4,1921]]
out=dict(ramp=ramp,column=[Cx,round(zc,2)],lights=lights,items=IT,special=SP_,yards=YD,cut=cut,trees=trees,bushes=bushes,walls=walls,vend=vend,poles=poles,cars=cars,beds=beds,shrine=lp)
json.dump(out,open(D+'nishi_buildings.json','w'),separators=(',',':'));import os;print({k:(len(v) if isinstance(v,list) else v) for k,v in out.items()},os.path.getsize(D+'nishi_buildings.json'))
pickle.dump(OCC,open('occ.pkl','wb'))
import cv2
Sc=1.1;im=np.full((int(2000*Sc),int(1080*Sc),3),(96,150,116),np.uint8)
def dr(g,c):
    for q in getattr(g,'geoms',[g]):
        if q.geom_type=='Polygon':cv2.fillPoly(im,[((np.array(r.coords)-[-2400,1140])*Sc).astype(int) for r in [q.exterior]+list(q.interiors)],c)
dr(EX,(70,66,62));dr(LU,(120,124,130));dr(RL.buffer(17),(150,120,60));dr(RP,(170,170,170));dr(walk,(140,150,155));dr(unary_union(list(AS.values())),(84,82,84));dr(pond,(170,140,60));dr(PU,(150,200,215));dr(YU,(150,156,160))
CO=dict(Garage=(60,80,170),Garage_B=(120,120,50),Factory=(130,140,140),House=(150,190,210),Danchi=(170,200,215),CarWash=(150,150,50),PartsMall=(60,130,210),TyreShop=(40,190,220),Bowling=(60,60,160),ParkingTower=(180,130,80),UsedCars=(60,170,220),Shop=(70,100,130),ModernHouse=(200,200,200),CornerStore=(90,220,240),Apartment=(150,170,190),OldHouse=(90,110,140),TempleHall=(40,60,120),Playground=(60,60,230),FoodTruck=(60,60,240))
for it,o in zip(IT,OCC):
    dr(o,CO[it[0]]);a=math.radians(it[4]);w,d=SZ[it[0]];p=(it[1]-math.sin(a)*d/2,it[2]-math.cos(a)*d/2);cv2.circle(im,(int((p[0]+2400)*Sc),int((p[1]-1140)*Sc)),3,(0,0,0),-1)
for t in g0['trees']+trees: cv2.circle(im,(int((t[0]+2400)*Sc),int((t[1]-1140)*Sc)),6,(50,110,40),-1)
for r in poles:
    for a,b in zip(r,r[1:]): cv2.line(im,(int((a[0]+2400)*Sc),int((a[1]-1140)*Sc)),(int((b[0]+2400)*Sc),int((b[1]-1140)*Sc)),(20,20,20),1)
for t in vend: cv2.circle(im,(int((t[0]+2400)*Sc),int((t[1]-1140)*Sc)),3,(0,0,255),-1)
for w in walls: cv2.line(im,(int((w[0]+2400)*Sc),int((w[1]-1140)*Sc)),(int((w[2]+2400)*Sc),int((w[3]-1140)*Sc)),(200,220,220),2)
dr(allot,(70,110,130))
cv2.imwrite('/tmp/h.png',im)

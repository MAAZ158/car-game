# writes Data/ginmon.json: buildings, lamps, planters, carpets, arcade, garden, forecourt, drive
import pickle,random,json,collections
from base import *;from lay import rect,walk,roads
items,zones,KIT,bl,plots=pickle.load(open('lay.pkl','rb'));random.seed(11)
B_=unary_union([rect(x,z,f,*KIT[k][:2]) for k,x,z,f in items if k!='Cafe']);DL=unary_union([rect(o['pos'][0],o['pos'][2],(o['look'][0],o['look'][2]),114,130) for o in Mk['dealership_plots']])
out=[];car=[];last=None
for k,x,z,f in items:
    if k=='Cafe': continue
    w,d,h=KIT[k];r=np.array([-f[1],f[0]],float);F=np.array(f,float);v=lambda *a:random.choice(a)
    if k=='Flagship':                                  # V1: glass on the building's left (-r), V2 on the right; take the side with more room
        fr={s:min([Polygon(rect(x+r[0]*s*(w/2+q),z+r[1]*s*(w/2+q),f,2,d*.6).exterior).intersects(B_)*-q+999*(not rect(x+r[0]*s*(w/2+q),z+r[1]*s*(w/2+q),f,2,d*.6).intersects(B_)) for q in(3,8,14)]) for s in(-1,1)}
        n='Gin_Flagship_V1' if fr[-1]>=fr[1] else 'Gin_Flagship_V2'
    else: n=dict(Lantern=v('Gin_PanelTower','Gin_PanelTower','Gin_PanelTower_B'),Salon=v('Gin_Salon_V1','Gin_Salon_V2'),Boutique=v('Gin_Boutique_V1','Gin_Boutique_V2'),Townhouse=v('Gin_Townhouse_V1','Gin_Townhouse_V2','Gin_Townhouse_B_V1','Gin_Townhouse_B_V2'),Clock='Gin_Clock',Hotel='Gin_Hotel',Theatre='Gin_Theatre',Department='Gin_Department',Garage='Shin_ParkingGarage')[k]
    out.append([n,round(float(x),1),round(float(z),1),int(f[0]),int(f[1])])
    if k in('Flagship','Clock','Hotel','Theatre','Department'): car.append([round(float(x+F[0]*d/2),1),round(float(z+F[1]*d/2),1),int(f[0]),int(f[1]),7 if k in('Flagship',) else 10])
g_=[(r,l) for r,l in near if r['mode']=='ground'];area=box(-1514,1010,-318,2720)
others=lambda i:unary_union([l.buffer(r['width']/2+3) for r,l in g_ if r['id']!=i])
plan=[];lamps=[];zd={k:q for k,q in zones};drive=zd['drive'].buffer(4);fcz=zd['forecourt']
def along(rid,off,step,start,kind,sides=(-1,1)):
    r,l=[x for x in g_ if x[0]['id']==rid][0];O=others(rid)
    for s_ in sides:
        for s in np.arange(start,l.length,step):
            p,q=l.interpolate(s),l.interpolate(min(s+1,l.length));t=np.array([q.x-p.x,q.y-p.y]);t/=max(np.hypot(*t),1e-6);n=np.array([-t[1],t[0]])*s_;c=(p.x+n[0]*off,p.y+n[1]*off);C=Point(c)
            if not area.contains(C) or O.distance(C)<3 or B_.distance(C)<1.5 or DL.distance(C)<6 or drive.contains(C) or any(math.hypot(c[0]-a[0]-a[2]*5,c[1]-a[1]-a[3]*5)<11 for a in car) or any(math.hypot(c[0]-a[0],c[1]-a[1])<11 for a in plan+lamps): continue
            (plan if kind=='p' else lamps).append([round(c[0],1),round(c[1],1),round(-n[0],3),round(-n[1],3)])
for i in('ginmon_dori',): along(i,38,72,20,'p');along(i,37,72,56,'l')
for i in('market_st','ginmon_back','central_ave'): along(i,37,110,40,'l')
for i in('ginmon_x1',): along(i,29,110,30,'l',(1,) if [x for x in g_ if x[0]['id']==i][0][1].coords[0][1]>2000 else (-1,))
for i in('gm_suzu','gm_kasumi','gm_tsukimi','gm_hoshi','gm_hotaru'): along(i,18.4,130,40,'l',(1,));along(i,18.4,130,105,'l',(-1,))
along('market_st',38,110,95,'p')
G=zd['garden'];gc=G.centroid;cafe=[i for i in items if i[0]=='Cafe'][0]
gb=G.buffer(-3).minimum_rotated_rectangle
trees=[[round(gc.x+dx,1),round(gc.y+dz,1)] for dx in(-125,-90,-55,55,90) for dz in(-30,30) if G.buffer(-9).contains(Point(gc.x+dx,gc.y+dz)) and math.hypot(gc.x+dx-cafe[1],gc.y+dz-cafe[2])>30]
ts=[l for r,l in g_ if r['id']=='gm_tsukimi'][0];xs=[p for p in ts.coords];zt=ts.interpolate(ts.project(Point(-680,1894))).y
W_l=[b for b in bl if b.contains(Point(-750,1957))][0].bounds
D_=dict(note='Ginmon, 26 Dec 2026. buildings: name in GinKit (Shin_ParkingGarage in CityKit), x, z, direction of the front. carpets: x, z of the front, direction, width. lamps, planters: x, z, direction to the road. arcade: glass roof over Tsukimi Street from x0 to x1 at z. garden: outline. forecourt: x0, z0, x1, z1. drive: car park entrance to the street, 48 wide',
 buildings=out,carpets=car,lamps=lamps,planters=plan,arcade=[round(W_l[0]+14),round(W_l[2]-12),round(zt,1)],
 garden=dict(p=[[round(a,1),round(b,1)] for a,b in G.exterior.simplify(1).coords[:-1]],c=[round(gc.x,1),round(gc.y,1)],cafes=[['Gin_Cafe',-606,2212,-1,0],['Gin_Cafe_B',-845,2263,-1,0]],trees=[t for t in trees if t!=[-848.7,2267.3]]),forecourt=[round(v,1) for v in fcz.bounds],drive=[-1300,2419,-1300,2352])
json.dump(D_,open(D+'ginmon.json','w'),separators=(',',':'));print(collections.Counter(o[0] for o in out),len(out));print({k:(len(v) if isinstance(v,list) else v) for k,v in D_.items() if k!='note'},D_['arcade'],D_['forecourt'])
T=dict(Flagship=7943,PanelTower=4780,Salon=4300,Boutique=3340,Townhouse=3390,Clock=8362,Hotel=11612,Theatre=7306,Department=7920);print('triangles',sum(next((v for k,v in T.items() if k in o[0]),3938) for o in out))

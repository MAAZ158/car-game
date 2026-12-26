# Data for Midtown M1, the city centre: main square, boulevard, sky tower, twin towers. Writes Data/midtown.json. Run by Claude in chat only.
import sys;sys.path.insert(0,'/home/claude/mid')
from base import *
KIT=dict(SkyTower=(86,86),Twin=(190,60),Step=(60,60),Round=(56,56),Office=(60,46))
N,S_,E,W_=(0,-1),(0,1),(1,0),(-1,0);CX=-152
b=[('SkyTower',CX,1251,S_),('Step',CX-83,1264,S_),('Step',CX+83,1264,S_),('Twin',160,1240,S_),('Twin',160,1420,N),
('Step',-242.9,1118.8,W_),('Office',-171.9,1114.8,N),('Round',-52,1128.8,E),
('Round',84,1150,W_),('Step',225.8,1166.1,E),('Step',82,1490,W_),('Round',151,1510.9,S_),('Round',241,1490,E)]
P=dict(x0=-277,z0=1205,x1=-26,z1=1501);Q=dict(x0=57,z0=1271,x1=265,z1=1389);Z=(1308,1352)
planters=[(CX+s*o,1301) for s in(-1,1) for o in(56,109)]+[(CX+s*o,1360) for s in(-1,1) for o in(40,62,110)]+[(x,z) for z in(1299,1361) for x in(66,128,192,256)]
lawns=[(CX+s*34,1380,CX+s*72,1440) for s in(-1,1)];lawns=[(min(a,c),z0,max(a,c),z1) for a,z0,c,z1 in lawns]
lt=[(CX+s*o,z) for s in(-1,1) for o in(43,63) for z in(1390,1410,1430)]
cafes=[(CX+s*54,1468) for s in(-1,1)];metro=[(CX+s*104,1459) for s in(-1,1)];bays=[(CX+s*104,1372,1432,-s) for s in(-1,1)]
lamps=[(x,z,f,0) for x,f in((-289,-1),(-13,1),(41.5,-1)) for z in(1112,1178,1222,1376,1442)]
lamps+=[(CX+s*o,1306.5,0,1) for s in(-1,1) for o in(22,98)]+[(CX+s*o,1353.5,0,-1) for s in(-1,1) for o in(22,98)]+[(x,z,0,f) for x in(100,160,220) for z,f in((1306.5,1),(1353.5,-1))]
D_=dict(note='Midtown M1, the city centre. x, z in studs; buildings: name, x, z, front x, front z. Made by Tools/midtown/test_part.py',
 buildings=[['Mid_'+k,x,z,*f] for k,x,z,f in b],plaza=P,court=Q,boulevard=dict(z=Z,parts=[[P['x0'],P['x1']],[Q['x0'],Q['x1']]],zebra=[-270,-33,64,258]),
 aprons=[[-26,1330,-9.5,1330,44],[-277,1330,-293.5,1330,44],[57,1330,39.5,1330,44],[265,1330,281.5,1330,44]],
 pool=[CX-16,1376,CX+16,1488],lawns=lawns,lawn_trees=lt,cafes=cafes,metro=metro,bays=bays,benches=[[CX+s*22,z,-s] for s in(-1,1) for z in(1394,1418,1442)],
 bridge=dict(x0=-39.5,x1=65.5,z=1252,up=27,posts=[-17,47]),planters=planters,lamps=lamps)
def rect(x,z,f,w,d):
    f=np.array(f,float);r=np.array([-f[1],f[0]]);c=np.array([x,z]);return Polygon([c+r*a*w/2+f*q*d/2 for a,q in((-1,-1),(1,-1),(1,1),(-1,1))])
O=[('tower '+k+str((x,z)),(Point(x,z).buffer(43) if k=='SkyTower' else rect(x,z,f,*KIT[k]))) for k,x,z,f in b]
road=unary_union([l.buffer(r['width']/2) for r,l in near if r['mode'] in('ground','bridge')])
O+=[('road',road)]+[('boulevard',box(x0,Z[0],x1,Z[1])) for x0,x1 in D_['boulevard']['parts']]+[('apron',LineString([a[:2],a[2:4]]).buffer(a[4]/2,cap_style='flat')) for a in D_['aprons']]
O+=[('pool',box(*D_['pool']).buffer(2))]+[('lawn',box(*l)) for l in lawns]+[('cafe',box(x-23,z-15,x+23,z+15)) for x,z in cafes]+[('metro',box(x-10,z-20,x+10,z+20)) for x,z in metro]+[('bays',box(x-12,z0,x+12,z1)) for x,z0,z1,_ in bays]
O+=[('aisle',box(min(x+s*12,x+s*31),1352,max(x+s*12,x+s*31),1432)) for x,_,_,s in bays]
O+=[('planter',Point(p).buffer(4.5)) for p in planters]+[('lamp',Point(l[:2]).buffer(.8)) for l in lamps]+[('bench',Point(q[:2]).buffer(3)) for q in D_['benches']]+[('post',Point(x,1252).buffer(2)) for x in D_['bridge']['posts']]
bad=0
for i,(k,q) in enumerate(O):
    for k2,q2 in O[i+1:]:
        if {k,k2}<= {'road','apron','boulevard'}: continue
        if q.intersection(q2).area>.05: print('OVERLAP',k,k2,round(q.intersection(q2).area,1),q2.centroid.coords[0]);bad+=1
json.dump(D_,open(D+'midtown.json','w'));print(len(b),'towers',len(planters)+len(lt),'trees',len(lamps),'lamps, overlaps',bad)

# Data for Midtown M1 (the plaza with the glass ring, sky tower, twin towers). Writes Data/midtown.json. Run by Claude in chat only.
import json,sys;sys.path.insert(0,'/home/claude/mid')
from base import *
KIT=dict(SkyTower=(86,86,360),Twin=(190,60,230),Slab=(76,46,210),Step=(60,60,250),Round=(56,56,180),Office=(60,46,110))
N,S_,E,W_=(0,-1),(0,1),(1,0),(-1,0)
b=[('SkyTower',-152,1262,S_),('Twin',160,1240,S_),('Twin',160,1420,N),
('Step',-242.9,1118.8,W_),('Slab',-254.9,1205,W_),('Office',-171.9,1114.8,N),('Round',-52,1128.8,E),('Office',-48.5,1200,E),
('Slab',79.1,1153.1,W_),('Step',225.8,1166.1,E),('Step',82,1490,W_),('Round',151,1510.9,S_),('Slab',246.3,1498,E)]
P=dict(x0=-277,z0=1250,x1=-26,z1=1501)
C=(-152,1410)
trees=[(-262,1392),(-262,1438),(-262,1484),(-42,1436),(-42,1484),(-208,1491),(-96,1491)]+[(x,z) for z in(1301,1359) for x in(72,128,192,248)]
lamps=[]
for x,f in((-289,-1),(-13,1),(41.5,-1)):
    for z in(1112,1178,1244,1376,1442):
        lamps.append((x,z,f,0))
D_=dict(note='Midtown M1: plaza, glass ring, towers. x, z in studs; buildings: name, x, z, front x, front z. Made by Tools/midtown/test_part.py',
 buildings=[['Mid_'+k,x,z,*f] for k,x,z,f in b],plaza=P,ring=dict(c=C,inner=46,outer=86,lane=66,up=26,columns=57,merge=73),
 spirals=[dict(name='Up',s=1,th=315,ang=495,e=51.6),dict(name='Down',s=-1,th=225,ang=495,e=50.6)],
 walk=[[-67.5,1404],[0,1384],[66,1416]],
 court=dict(x0=57,z0=1271,x1=265,z1=1389,lane=[1316,1344]),
 aprons=[[-26,1303.8,-9.5,1303.8,26],[-277,1303.8,-293.5,1303.8,26],[-152,1501,-152,1515,32],[57,1330,39.5,1330,28],[265,1330,281.5,1330,28]],
 trees=trees,lamps=lamps)
def rect(x,z,f,w,d):
    f=np.array(f,float);r=np.array([-f[1],f[0]]);c=np.array([x,z]);return Polygon([c+r*a*w/2+f*q*d/2 for a,q in((-1,-1),(1,-1),(1,1),(-1,1))])
Q=[(k,(Point(x,z).buffer(43) if k=='SkyTower' else rect(x,z,f,*KIT[k][:2]))) for k,x,z,f in b]
road=unary_union([l.buffer(r['width']/2) for r,l in near if r['mode'] in('ground','bridge')])
ap=[LineString([a[:2],a[2:4]]).buffer(a[4]/2,cap_style='flat') for a in D_['aprons']]
sp=[]
for s in D_['spirals']:
    t=math.radians(s['th']);H=(C[0]+math.cos(t)*105,C[1]+math.sin(t)*105);sp.append(Point(*H).buffer(44.5))
    x1=P['x1'] if s['s']==1 else P['x0'];sp.append(box(min(H[0],x1),1291.8,max(H[0],x1),1315.8))
zone=[('spiral',g) for g in sp]+[('ring',Point(*C).buffer(87))]+[('apron',a) for a in ap]+[('lane',box(57,1316,265,1344))]
for i,(k,q) in enumerate(Q):
    if q.intersects(road): print('ON ROAD',k,b[i][1:3],q.intersection(road).area)
    for k2,q2 in Q[i+1:]:
        if q.distance(q2)<8: print('close',k,k2,round(q.distance(q2),1))
    for k2,q2 in zone:
        if q.distance(q2)<2: print('zone',k,k2,round(q.distance(q2),1))
for t in trees:
    for k2,q2 in zone+Q:
        if Point(*t).distance(q2)<5: print('tree',t,k2,round(Point(*t).distance(q2),1))
    if Point(*t).distance(road)<5: print('tree road',t)
for l in lamps:
    for k2,q2 in zone+Q:
        if Point(*l[:2]).distance(q2)<2: print('lamp',l,k2)
    if Point(*l[:2]).intersects(road): print('lamp road',l)
json.dump(D_,open(D+'midtown.json','w'));print(len(b),len(trees),len(lamps),'ok')

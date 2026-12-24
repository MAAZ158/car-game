import json,pickle,math,numpy as np
from shapely.geometry import LineString,Polygon,Point,box
from shapely.affinity import rotate
from shapely.ops import unary_union
L=json.load(open('lanes.json'));Y=json.load(open('places.json'));g=pickle.load(open('geo.pkl','rb'));T=json.load(open('train.json'))['p']
D=json.load(open('/home/claude/car-game/Assets/City/Map/Data/shinbaya_buildings.json'))
A=unary_union([LineString(o['p']).buffer(12) for o in L])
print('street lamps in lanes',sum(A.contains(Point(l[0],l[2])) for l in D['lamps']))
ALL=unary_union(g['bl']+g['legs'])
# round pads where a lane bends too sharply for 10 studs radius: centre, radius, only where nothing stands
pads=[]
for o in L:
    l=LineString(o['p']);q=[np.array(l.interpolate(v).coords[0]) for v in np.arange(0,l.length,10)]
    for i in range(2,len(q)-2):
        u,v=q[i]-q[i-2],q[i+2]-q[i];a=abs(math.degrees(math.atan2(u[0]*v[1]-u[1]*v[0],u@v)))
        if a>38:
            r=min(20,Point(q[i]).distance(ALL)-1)
            if r>11 and all(math.hypot(q[i][0]-p[0],q[i][1]-p[1])>14 for p in pads): pads.append([round(float(q[i][0]),1),round(float(q[i][1]),1),round(r,1)])
yards=[]
for y in Y:
    if y['k']!='yard': continue
    P=Polygon(y['p']);m=P.minimum_rotated_rectangle;c=list(m.exterior.coords);a=math.degrees(math.atan2(c[1][1]-c[0][1],c[1][0]-c[0][0]));Q=rotate(P,-a,origin=(0,0));x0,z0,x1,z1=Q.bounds;s=[];w=4
    z=z0
    while z<z1-.5:
        i=LineString([(x0-1,z+w/2),(x1+1,z+w/2)]).intersection(Q)
        for k in getattr(i,'geoms',[i]):
            if k.length>3: s.append([round(k.bounds[0],1),round(k.bounds[2],1),round(z+w/2,1)])
        z+=w
    yards.append(dict(n=y['n'],a=round(a,3),w=w,s=s))
print('pads',len(pads),'strips',sum(len(y['s']) for y in yards))
out=dict(note='Approved by the owner 25 Dec 2026. lanes: middle line x, z, 20 wide. pads: x, z, radius at sharp bends. yards: strips along their own axis (turned by a degrees round 0, 0): from, to, middle. places: rectangles for later models. train: middle line of the deck, later.',width=20,lanes=[dict(id='L%02d'%o['b'],p=o['p']) for o in L],pads=pads,yards=yards,places=Y,train=T)
json.dump(out,open('/home/claude/car-game/Assets/City/Map/Data/shinbaya_lanes.json','w'),separators=(',',':'))
import os;print(os.path.getsize('/home/claude/car-game/Assets/City/Map/Data/shinbaya_lanes.json'))

import json,pickle,math,numpy as np
from shapely.geometry import LineString,Polygon,Point
from shapely.ops import unary_union
G='/home/claude/car-game/Assets/City/Map/Data/';R={r['id']:r for r in json.load(open(G+'roads.json'))['roads']};g=pickle.load(open('geo.pkl','rb'));L=json.load(open('lanes.json'));out=[]
lane=unary_union([LineString(o['p']).buffer(12) for o in L]);A=unary_union(g['bl']+g['legs'])
def yard(n,b,c,Rr):
    f=g['B'][b].intersection(Point(c).buffer(Rr)).difference(unary_union([u.buffer(5) for u in g['bl']+g['legs'] if u.distance(Point(c))<Rr+90])).difference(g['walk'].buffer(3)).difference(g['lots'].buffer(4)).buffer(-14).buffer(14)
    f=max(getattr(f,'geoms',[f]),key=lambda q:q.area if q.distance(Point(c))<1 else 0);out.append(dict(n=n,k='yard',b=b,p=[[round(x,1),round(z,1)] for x,z in f.simplify(1).exterior.coords]))
    return f
def rect(n,c,w,d,a):
    k,s=math.cos(math.radians(a)),math.sin(math.radians(a));q=Polygon([(c[0]+k*i*w/2-s*j*d/2,c[1]+s*i*w/2+k*j*d/2) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))]);out.append(dict(n=n,k='rect',c=c,size=[w,d],a=a,p=[[round(x,1),round(z,1)] for x,z in q.exterior.coords]));print(n,'to buildings',round(q.distance(A),1),'to lane',round(q.distance(lane),1),'to street',round(q.distance(g['paved']),1));return q
hub=yard('City centre',22,(1956,568),130)
yard('Night market',17,(1902,1788),130);yard('Drift yard',90,(3066,829),170);yard('Blossom garden',23,(1629,453),150);yard('Car park',66,(3227,224),140);yard('Car park',34,(1062,1590),150)
rect('Parking garage',(2040,1562),150,100,0);rect('Basketball 1',(2237,446),104,60,0);rect('Basketball 2',(919,921),104,60,170)
# convenience store in the city centre: largest margin
best=None
for x in range(1860,2060,6):
    for z in range(470,680,6):
        for a in range(0,180,15):
            k,s=math.cos(math.radians(a)),math.sin(math.radians(a));q=Polygon([(x+k*i*28-s*j*20,z+s*i*28+k*j*20) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))])
            if hub.contains(q) and q.distance(lane)>2:
                v=hub.exterior.distance(q)
                if best is None or v<best[0]: best=(v,x,z,a)
if best: rect('Convenience store',(best[1],best[2]),56,40,best[3])
# train line over the avenues
P=lambda i,a=0,b=None:[(p[0],p[2]) for p in R[i]['points']][a:b]
p6=[p for p in P('sb_006') if p[1]>-230];p7=P('sb_007')[::-1];p5=[p for p in P('sb_005') if p[0]<2760];p3=[p for p in P('sb_003')[::-1]];p2=P('sb_002')
l=[*p6,*p7[1:-6],*p5,*[p for p in p3 if p[0]<2340],*[p for p in p2 if p[0]<1790]]
q=LineString(l);n=int(q.length/40);z=np.array([q.interpolate(k/n,normalized=True).coords[0] for k in range(n+1)])
for _ in range(14): z[1:-1]=z[1:-1]*.4+(z[:-2]+z[2:])*.3
from shapely.ops import nearest_points
for _ in range(400):                                        # away from walls, then smooth again
    y=z.copy()
    for i in range(1,len(z)-1):
        b=nearest_points(A,Point(z[i]))[0];v=z[i]-np.array([b.x,b.y]);e=np.hypot(*v)
        if 0<e<24: y[i]+=v/e*min(2,24-e)
        elif e==0: y[i]+=np.array([z[i-1][0]+z[i+1][0]-2*z[i][0],z[i-1][1]+z[i+1][1]-2*z[i][1]])*-.4
    y[1:-1]=y[1:-1]*.8+(y[:-2]+y[2:])*.1;z=y
t=LineString(z);d=t.buffer(13);print('train',round(t.length),'to buildings',round(t.distance(A),1),'cut',round(d.intersection(A).area),[ (round(u.centroid.x),round(u.centroid.y)) for u in g['bl'] if u.intersects(d)][:8])
json.dump(dict(p=[[round(float(x),1),round(float(y),1)] for x,y in z]),open('train.json','w'));json.dump(out,open('places.json','w'))

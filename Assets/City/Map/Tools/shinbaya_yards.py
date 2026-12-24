import pickle,json,math
from shapely.geometry import LineString,Polygon,Point
from shapely.ops import unary_union
g=pickle.load(open('geo.pkl','rb'));L={o['b']:o for o in json.load(open('lanes.json'))}
Y=[('Night market',57,(2008,1552),150),('Car meet',22,(1956,568),130),('Drift yard',90,(3066,829),170),('Blossom garden',23,(1629,453),150),('Car park 1',66,(3227,224),140),('Car park 2',34,(1062,1590),150)]
out=[]
for n,b,c,R in Y:
    f=g['B'][b].intersection(Point(c).buffer(R)).difference(unary_union([u.buffer(5) for u in g['bl']+g['legs'] if u.distance(Point(c))<R+90])).difference(g['walk'].buffer(3)).difference(g['lots'].buffer(4)).buffer(-14).buffer(14)
    f=max(getattr(f,'geoms',[f]),key=lambda q:q.area if q.distance(Point(c))<1 else 0)
    l=LineString(L[b]['p']);print(n,round(f.area),'lane inside',round(l.intersection(f).length));out.append(dict(n=n,b=b,c=c,p=[[round(x,1),round(z,1)] for x,z in f.simplify(1).exterior.coords]))
json.dump(out,open('yards.json','w'))

# N4: the railway: middle line with a round bend, height, portals, platforms
import json,math,pickle,cv2,numpy as np
from shapely.geometry import LineString,Point,Polygon
from shapely.ops import unary_union
D='/home/claude/car-game/Assets/City/Map/Data/'
g=pickle.load(open('geo.pkl','rb'));Bd=json.load(open(D+'shinbaya_buildings.json'))['buildings'];R_=json.load(open(D+'roads.json'))['roads'];PL=json.load(open('places.json'));L=json.load(open('lanes.json'))
P=np.array(json.load(open('train.json'))['p'],float);hm=cv2.imread(D+'heightmap_16bit.png',-1).astype(float)/65535*1000-40
gy=lambda x,z:hm[int((z+4750)//4),int((x+4750)//4)]
rd=[(r,LineString([(q[0],q[2]) for q in r['points']])) for r in R_]
streets=unary_union([l.buffer(r['width']/2,cap_style='flat') for r,l in rd if not r['id'].startswith('ring_c')]);lanes=unary_union([LineString(o['p']).buffer(11) for o in L])
nb=[u for u in g['bl']];
def name(u): c=u.centroid;b=min(Bd,key=lambda b:(b[1]-c.x)**2+(b[3]-c.y)**2);return (b[0],round(b[1]),round(b[3]),round(math.hypot(b[1]-c.x,b[3]-c.y)))
# corner: two straight tangents, circle of radius r
T=LineString(P);i0=[i for i in range(len(P)) if np.hypot(*(P[i]-(2700,1468)))<18][0];i1=[i for i in range(len(P)) if np.hypot(*(P[i]-(2520,1803)))<18][0]
a,da=P[i0],P[i0]-P[i0-3];b,db=P[i1],P[i1+3]-P[i1];da/=np.hypot(*da);db/=np.hypot(*db)
def bend(r,sh=0,sv=0):
    A=np.array([da,-db]).T;u=np.linalg.solve(A,b-a);X=a+da*u[0];th=math.acos(np.clip(da@db,-1,1));t=r*math.tan(th/2)
    s=X-da*t;nrm=np.array([-da[1],da[0]]);nrm*=np.sign(nrm@db);c=s+nrm*r;o=[]
    for k in range(41):
        q=th*k/40;o.append(c-nrm*r*math.cos(q)+da*r*math.sin(q))
    return X,t,np.array(o)
def line(r):
    X,t,o=bend(r);pre=[p for p in P[:i0+1] if (o[0]-p)@da>8];post=[p for p in P[i1:] if (p-o[-1])@db>8];return LineString(np.vstack([pre,o,post]))
if __name__=='__main__':
    X,t,_=bend(200);print('corner',X,'turn',round(math.degrees(math.acos(da@db))))
    for r in(140,170,200,230,260,300):
        l=line(r);h=[name(u) for u in nb if u.distance(l)<15];print(r,round(l.length),len(h),h)

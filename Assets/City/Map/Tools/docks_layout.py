import json,random,numpy as np,heapq
from shapely.geometry import Polygon,LineString,Point,box
from shapely.ops import unary_union
from shapely.affinity import rotate,translate
R={r['id']:r for r in json.load(open('/home/claude/car-game/Assets/City/Map/Data/roads.json'))['roads']}
ln=lambda i:LineString([(p[0],p[2]) for p in R[i]['points']])
DR,QR=ln('docks_rd').buffer(32),ln('quay_rd').buffer(24)
def cx(i,z): p=np.array(R[i]['points']);p=p[np.argsort(p[:,2])];return float(np.interp(z,p[:,2],p[:,0]))
Z=np.arange(945,1993,8);YARD=Polygon([(cx('docks_rd',z)+42,z) for z in Z]+[(3944,z) for z in Z[::-1]])
PIER=unary_union([ln(i).buffer(19) for i in('pier_2','pier_3','pier_4')]+[LineString([(3700,z),(3990,z)]).buffer(19) for z in(912,1467,2020)])
CR=[1600,1840];LEG=unary_union([box(x-5,z-15,x+5,z+15) for z in CR for x in(3890,3949)])
L,W=21.7,8.7;GAP=13
random.seed(8);G=[];U=None
# straight rows along the quay, two containers deep, 16 studs of lane between rows; blocks of 1 to 4 joined end to end, cross gaps staggered
ROWS=[3926,3892,3858,3824]
for r,x in enumerate(ROWS):
    z=950+(r%2)*26+random.uniform(0,10)
    while z<1990:
        m=random.choices((1,2,3,4),(12,34,34,20))[0];done=False
        while m and not done:
            for n in ((2,1) if random.random()<.8 else (1,)):
                l=m*22-.3;w=n*9.1-.4;b=box(x-w/2,z,x+w/2,z+l)
                if YARD.contains(b) and not b.intersects(PIER) and b.distance(LEG)>=9: G.append((x,z+l/2,0,n,m));U=b if U is None else unary_union([U,b]);z+=l+random.choice((15,16,18,20));done=True;break
            if not done: m-=1
        if not done: z+=4
# single containers and stacks
C=[];col=lambda:random.randrange(4);H=[]
for x,z,a,n,m in G:
    t=np.radians(a);u=np.array([np.cos(t),np.sin(t)]);v=np.array([-np.sin(t),np.cos(t)])
    for i in range(n):
        for j in range(m):
            c=np.array([x,z])+u*(i-(n-1)/2)*9.1+v*(j-(m-1)/2)*22;h=random.choices((1,2),(52,48))[0];H.append([*c,a,h])
three=random.sample([k for k,h in enumerate(H) if h[3]==2],max(4,round(len(H)*.07)))
for k in three: H[k][3]=3
for x,z,a,h in H:
    for q in range(h): C.append([round(x,2),q,round(z,2),round(a+180*random.randrange(2),1),col()])
# car check: 7.2 wide car with 1.5 room each side; from Docks Road to Quay side, and along
car=4.6+.5;free=YARD.buffer(12).union(PIER).difference(unary_union([U,LEG]).buffer(car));big=max(getattr(free,'geoms',[free]),key=lambda g:g.area)
print('groups',len(G),'spots',len(H),'containers',len(C),'heights',{k:sum(h[3]==k for h in H) for k in(1,2,3)},'drivable area joined',round(big.area/free.area,3))
B=[translate(rotate(box(-(n*9.1-.4)/2,-(m*22-.3)/2,(n*9.1-.4)/2,(m*22-.3)/2),a,origin=(0,0)),x,z) for x,z,a,n,m in G]
gp=[min(b.distance(o) for o in B if o is not b) for b in B];print('gap to nearest group min/median/max',np.percentile(gp,[0,50,100]).round(1))
# longest straight sight line inside
print('density',round(U.area/YARD.area,2))
json.dump(dict(C=C,H=H,cr=CR),open('yard.json','w'))
small=[(round(g.area),[round(v) for v in g.representative_point().coords[0]]) for g in getattr(free,'geoms',[]) if g is not big and g.area>5];print('cut off spots',small)
import cv2
S=2.2;x0,z0=3740,900;im=np.full((int((3965-x0)*S),int(1140*S),3),(200,206,208),np.uint8)
T=lambda g:np.array([[int((z-z0)*S),int((3965-x)*S)] for x,z in g.exterior.coords])
def pg(g,c):
    for q in getattr(g,'geoms',[g]): cv2.fillPoly(im,[T(q)],c,cv2.LINE_AA)
pg(DR,(90,84,80));pg(free,(190,214,190));pg(LEG,(40,160,240))
for b,(x,z,a,n,m) in zip(B,G): pg(b,(60,70,170))
for x,z,a,h in H: cv2.putText(im,str(h),(int((z-z0)*S)-6,int((3965-x)*S)+6),0,.5,(255,255,255),1,cv2.LINE_AA)
cv2.imwrite('/tmp/yard.png',cv2.resize(im,(1700,int(im.shape[0]*1700/im.shape[1])),interpolation=cv2.INTER_AREA))

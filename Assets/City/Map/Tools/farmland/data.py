
import pickle,json,numpy as np,math
from shapely.geometry import Point,LineString
L=pickle.load(open('/home/claude/farm/layout.pkl','rb'));globals().update({k:L[k] for k in('T','corn','way','free','X0','Z0','C','NBX','NBZ','gx','gz','YARD','TL','big','dist')})
D='/home/claude/car-game/Assets/City/Map/Data/';A64='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/'
G=10.8;R1=lambda v:round(float(v),1)
# lone trees and wind pumps on high ground in the corn
H2=T.copy();cand=[]
for j in range(6,len(gz)-6):
    for i in range(6,len(gx)-6):
        if free[j,i] and dist[j,i]>110 and T[j,i]>=T[j-5:j+6,i-5:i+6].max()-.02: cand.append((T[j,i]-T[max(0,j-14):j+15,max(0,i-14):i+15].mean(),gx[i],gz[j]))
cand.sort(reverse=True);hill=[]
for h,x,z in cand:
    if all(math.hypot(x-p[0],z-p[1])>330 for p in hill) and all(math.hypot(x-q[0],z-q[1])>130 for q in YARD.values()) and min(l.distance(Point(x,z)) for l in TL.values())>34: hill.append((x,z,h))
hill=hill[:7];print('hills',[(round(a),round(b),round(c,1)) for a,b,c in hill])
cx=X0+C*(np.arange(NBX*8)+.5);cz=Z0+C*(np.arange(NBZ*8)+.5)
for x,z,_ in hill: corn[np.hypot(cx[None]-x,cz[:,None]-z)<15]=False
lo=float(np.floor(T.min()-1));q=np.round((T-lo)/.02).astype(int);assert q.max()<4096,q.max()
ground=[''.join(A64[v//64]+A64[v%64] for v in row) for row in q]
bl=[]
for j in range(NBZ):
    row=[]
    for i in range(NBX):
        m=corn[j*8:j*8+8,i*8:i*8+8]
        if not m.any(): row.append('0')
        elif m.all(): row.append('1')
        else: row.append(''.join('%x'%sum(int(m[a,b+k])<<k for k in range(4)) for a in range(8) for b in(0,4)))
    bl.append(','.join(row))
wy=[''.join(str(int(way[j*8+4,i*8+4])) for i in range(NBX)) for j in range(NBZ)]
def dump(n,o): s=json.dumps(o,separators=(',',':'));assert len(s)<200000,(n,len(s));open(D+n,'w').write(s);print(n,len(s))
dump('farmland_1.json',dict(x0=X0,z0=Z0,step=G,low=lo,rows=ground))
dump('farmland_2.json',dict(x0=X0,z0=Z0,cell=C,nx=NBX,nz=NBZ,blocks=bl,way=wy))
free2=[''.join('1' if v else '0' for v in r) for r in free]
tr={k:[[R1(v[0]),R1(v[1])] for v in l.segmentize(14).coords] for k,l in TL.items()}
rot=lambda a:a
items=[ # kit part, x, z, turn in degrees (0 = front to -Z), size
 ['Farm_House',-4096,792,172,1],['Farm_WindPump',-4020,776,20,1],['Farm_Shed',-4026,836,200,1],['Farm_Bale',-4046,842,25,1],['Farm_Bale',-4039,846,70,.95],
 ['Farm_Barn',-3470,820,None,1],['Farm_Silo',-3508,786,0,1],['Farm_Silo',-3432,856,40,1.1],['Farm_Bale',-3512,846,10,1],['Farm_Bale',-3505,852,55,1],['Farm_Bale',-3430,790,80,.95],
 ['Farm_Silo',-3484,1434,0,1.2],['Farm_Silo',-3456,1424,70,1.2],['Farm_Silo',-3428,1434,30,1],['Farm_Shed',-3440,1480,170,.9],['Farm_Bale',-3490,1476,40,1],
 ['Farm_Shed',-2486,316,150,1.1],['Farm_WindPump',-2522,282,60,.9],['Farm_Bale',-2478,284,0,1],
 ['Farm_WindPump',-4102,1446,-30,1],['Farm_Bale',-4072,1476,20,1],['Farm_Bale',-4078,1482,75,1]]
t3=TL['t3'];s=t3.project(Point(-3470,820));a,b=t3.interpolate(s-30),t3.interpolate(s+30);p=t3.interpolate(s)
for q in items:
    if q[3] is None: q[1],q[2],q[3]=R1(p.x),R1(p.y),R1(math.degrees(math.atan2(-(b.x-a.x),-(b.y-a.y))))
r=np.random.default_rng(3)
for k,(x,z,_) in enumerate(hill): items.append(['Farm_WindPump',R1(x),R1(z),R1(r.uniform(0,360)),1.1] if k in(1,4) else ['Tree',R1(x),R1(z),R1(r.uniform(0,360)),R1(r.uniform(1.0,1.25))])
# bales in the bare places
from scipy.ndimage import label
lb,n=label((big>2.15));nb=0
for k in range(1,n+1):
    J,I=np.where(lb==k)
    if len(J)<60: continue
    for _ in range(3):
        t=r.integers(len(J));x,z=cx[I[t]],cz[J[t]];gi,gj=int((x-X0)/G),int((z-Z0)/G)
        if free[gj,gi] and not corn[J[t]-1:J[t]+2,I[t]-1:I[t]+2].any() and min(l.distance(Point(x,z)) for l in TL.values())>14: items.append(['Farm_Bale',R1(x),R1(z),R1(r.uniform(0,180)),1]);nb+=1
poles=[]
for k in('t2','t9','t5','t18'):
    l=TL[k].parallel_offset(12,'left');l=max(getattr(l,'geoms',[l]),key=lambda g:g.length);n=int(l.length//74);poles.append([[R1(l.interpolate((i+.5)*l.length/n).x),R1(l.interpolate((i+.5)*l.length/n).y)] for i in range(n)])
fence=[]
for k,(x,z,hw,hd) in YARD.items():
    if k in('field',): continue
    P_=[(x+hw*1.16*math.cos(t),z+hd*1.16*math.sin(t)) for t in np.linspace(0,2*math.pi,int((hw+hd)*3.3/9))]
    run=[]
    for u in P_:
        if min(l.distance(Point(u)) for l in TL.values())<13 or r.random()<.06: 
            if len(run)>1: fence.append(run)
            run=[]
        else: run.append([R1(u[0]),R1(u[1])])
    if len(run)>1: fence.append(run)
dump('farmland_3.json',dict(free=free2,tracks=tr,width=15,yards=[list(v) for v in YARD.values()],items=items,poles=poles,fence=fence))
print('items',len(items),'bales',nb,'fence',sum(map(len,fence)),'poles',sum(map(len,poles)),'corn',int(corn.sum()),int(corn.sum())*8)

from base import *
import random,pickle
random.seed(4)
roads=unary_union([l.buffer(r['width']/2,join_style='mitre') for r,l in near if r['mode'] in('ground',)])
walk=unary_union([l.buffer(r['width']/2+(14 if r['width']>=64 else 11 if r['width']>=48 else 9),join_style='mitre') for r,l in near if r['mode']=='ground'])
G=box(-1514,1180,-318,2700)
bl=[b for b in box(-1700,1010,-318,2760).difference(walk).geoms if b.area>4000]
KIT=dict(Flagship=(60,56,74),Lantern=(44,44,96),Boutique=(34,36,46),Townhouse=(30,36,62),Salon=(50,36,62),Office=(60,50,90),Department=(130,70,80),Clock=(80,80,120),Hotel=(200,80,104),Theatre=(130,90,60),Garage=(150,100,45),Cafe=(40,28,18))
items=[];used=[];zones=[]
def rect(x,z,f,w,d):
    f=np.array(f,float);r=np.array([-f[1],f[0]]);c=np.array([x,z]);return Polygon([c+r*a*w/2+f*b*d/2 for a,b in((-1,-1),(1,-1),(1,1),(-1,1))])
plots=[rect(o['pos'][0],o['pos'][2],(o['look'][0],o['look'][2]),114,130) for o in Mk['dealership_plots'] if W.contains(Point(o['pos'][0],o['pos'][2]))]
def ok(q,b): return b.buffer(.3).contains(q) and all(q.distance(u)>=1.2 for u in used) and all(q.distance(p)>4 for p in plots)
def put(k,x,z,f,b,force=False):
    q=rect(x,z,f,*KIT[k][:2])
    if not force and not ok(q,b): return False
    items.append((k,x,z,f));used.append(q.buffer(-.01));return True
def snug(k,a,f,b,rng):                                 # slide in from the street until it fits
    w,d,_=KIT[k]
    for t in np.arange(rng[0],rng[1],1.):
        if f[0]==0: x,z=a,t if f[1]<0 else -t
        else: x,z=(t if f[0]<0 else -t),a
        q=rect(x,z,f,w,d)
        if ok(q,b): return x,z
def row(b,f,mix,lim=26,lo=None,hi=None):
    x0,z0,x1,z1=b.bounds;along=(x0,x1) if f[0]==0 else (z0,z1);a=along[0] if lo is None else lo;end=along[1] if hi is None else hi;last=None
    while a<end-20:
        c=[k for k in mix if k!=last];random.shuffle(c);done=False
        for k in c+[last] if last else c:
            w,d,_=KIT[k]
            s={(0,-1):z0,(0,1):-z1,(-1,0):x0,(1,0):-x1}[f]+d/2
            p=snug(k,a+w/2+.7,f,b,(s,s+lim))
            if p and a+w<end+1: put(k,*p,f,b);a+=w+1.4;last=k;done=True;break
        if not done: a+=2
def blk(x,z): return [b for b in bl if b.contains(Point(x,z))][0]
N,S_,E_,W_=(0,-1),(0,1),(1,0),(-1,0)
DORI=['Flagship','Lantern','Flagship','Salon'];MARK=['Flagship','Lantern','Flagship'];SMALL=['Salon','Boutique','Salon','Townhouse'];BACK=['Lantern','Salon','Flagship']
# landmark corners at the crossing
def corner(x,z,k,f): 
    b=blk(x,z);w,d,_=KIT[k];best=None
    for i in range(0,120,2):
        for j in range(0,60,2):
            q=(x+(i if x>-950 else -i),z+(j if z>1540 else -j))
            if ok(rect(*q,f,w,d),b) and (best is None or i+j<best[0]): best=(i+j,q)
    put(k,*best[1],f,b)
corner(-930,1640,'Clock',N);corner(-1062,1640,'Flagship',N);corner(-945,1475,'Lantern',S_);corner(-1070,1475,'Lantern',S_)

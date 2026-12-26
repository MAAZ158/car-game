from base import *
import random,pickle,collections
random.seed(8)
A=box(-312,540,276,2720)
RS=[(r,ln(r)) for r in R if r['mode'] in('ground','bridge') and ln(r).intersects(box(-500,300,420,3000))]
roads=unary_union([l.buffer(r['width']/2,join_style='mitre') for r,l in RS]);walk=unary_union([l.buffer(r['width']/2+(16 if r['width']>=48 else 9),join_style='mitre') for r,l in RS])
cut=box(-70,1884,330,1996)                                        # open ramp of the Ginmon tunnel
lot=box(121-66,2771-66,121+66,2771+66)
lanes=[LineString(q) for q in([(30,1330),(290,1330)],[(150,1604),(150,1866),(290,1866)],[(-330,1735),(0,1735)],[(290,2014),(150,2014),(150,2362)],[(-140,2384),(-140,2690),(-330,2690)],[(-160,560),(-160,800)],[(30,800),(290,800)])]
LA=unary_union([l.buffer(14) for l in lanes]);block=A.difference(walk).difference(cut).difference(lot).difference(unary_union([l.buffer(19) for l in lanes]))
bl=[b for b in block.geoms if b.area>3000]
KIT=dict(Landmark=(86,86,360),Twin=(190,60,230),Gate=(120,60,150),Exchange=(120,84,70),Slab=(76,46,210),Step=(60,60,250),Round=(56,56,180),Office=(60,46,110),Low=(46,40,64),Garage=(150,100,45))
items=[];used=[];zones=[]
def rect(x,z,f,w,d):
    f=np.array(f,float);r=np.array([-f[1],f[0]]);c=np.array([x,z]);return Polygon([c+r*a*w/2+f*b*d/2 for a,b in((-1,-1),(1,-1),(1,1),(-1,1))])
def ok(q,b): return b.buffer(.3).contains(q) and all(q.distance(u)>=10 for u in used)
def put(k,x,z,f,force=False):
    q=rect(x,z,f,*KIT[k][:2])
    if not force and not any(ok(q,b) for b in bl): print('no room',k,x,z);return False
    items.append((k,x,z,f));used.append(q);return True
N,S,E,W=(0,-1),(0,1),(1,0),(-1,0)
def row(b,f,mix,gap=12,lim=14):
    x0,z0,x1,z1=b.bounds;a,end=(x0,x1) if f[0]==0 else (z0,z1);last=None
    while a<end-36:
        c=mix[:];random.shuffle(c);c.sort(key=lambda k:k==last);hit=False
        for k in c:
            w,d,_=KIT[k];s={N:z0,S:-z1,W:x0,E:-x1}[f]+d/2
            for t in np.arange(s,s+lim,1.):
                p=(a+w/2,t if f==N else -t) if f[0]==0 else (t if f==W else -t,a+w/2);q=rect(*p,f,w,d)
                if a+w<=end+.5 and ok(q,b): items.append((k,*p,f));used.append(q);a+=w+gap;last=k;hit=True;break
            if hit: break
        if not hit: a+=3
def at(x,z): return [b for b in bl if b.distance(Point(x,z))<1][0]
# plaza at the end of Ginmon Dori, landmark tower north of it
pl=box(-272,1326,-34,1502);zones.append(('plaza',pl));used.append(pl.buffer(2));put('Landmark',-176,1266,S)
RC=(-152,1414);RI,RO=52,84;ring=Point(*RC).buffer(RO).difference(Point(*RC).buffer(RI))    # glass ring, deck 26 above the plaza
ramp=unary_union([LineString([(-84,1414),(-84,1236)]).buffer(16,cap_style='flat'),LineString([(-84,1220),(-20,1220)]).buffer(16,cap_style='square')]);zones+=[('ramp',ramp),('ring',ring)];used.append(ramp.buffer(1))
walkw=LineString([(-70,1396),(40,1380),(134,1406)]).buffer(6);zones.append(('walk',walkw))
put('Twin',160,1240,S,True);zones.append(('bridges',box(130,1236,190,1244)))
put('Twin',160,1420,N,True)
put('Exchange',-165,1803,N)
put('Gate',150,2180,S,True)
put('Garage',-150,1960,W);dr=box(-312,1936,-200,1984);zones.append(('drive',dr));used.append(dr)
T=['Slab','Step','Round','Slab'];M=['Office','Round','Office','Slab'];Lw=['Office','Low','Office','Low']
for b in sorted(bl,key=lambda b:b.bounds[1]):
    x0,z0,x1,z1=b.bounds;mix=M if z0<1050 else Lw if z0>2500 else T+['Office']
    fs=[]
    for f in(W,E,N,S): fs.append(f)
    for f in fs: row(b,f,mix)
print(collections.Counter(i[0] for i in items),len(items));pickle.dump((items,zones,KIT,lanes),open('lay.pkl','wb'))

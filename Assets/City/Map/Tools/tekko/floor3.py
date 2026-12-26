import json,sys;sys.path.insert(0,'/home/claude/mid')
from base import *
from shapely import affinity
import pickle
L=pickle.load(open('lay.pkl','rb'));p='/home/claude/car-game/Assets/City/Map/Data/tekko.json';d=json.load(open(p))
Zs=box(-4435,3210,-3735,3600).intersection(L['free'])
best=None
for x0 in range(-4380,-4350,4):
    for x1 in range(-3790,-3745,4):
        for z0 in range(3222,3262,4):
            for z1 in range(3548,3576,4):
                b=box(x0,z0,x1,z1)
                if L['free'].contains(b.buffer(10.5,join_style='mitre')) and (best is None or b.area>best.area): best=b
SL=best;print('slab',SL.bounds)
SZ=dict(Workshop=(150,52),ScrapCrane=(105,60),Crusher=(34,22),Stack=(17,9),Cube=(30,20),Tyres=(9,9),Mast=(5,5),Tree=(16,16),Coils=(60,24))
def shp(n,x,z,a):
    w,h=SZ.get(n,(20,20));return affinity.translate(affinity.rotate(box(-w/2,-h/2,w/2,h/2),-a,origin=(0,0)),x,z)
X0,Z0,X1,Z1=SL.bounds;keep=[];lost=[];moved=0
its=d['items']
for t,i in enumerate(its):
    if i[0]==3 and Zs.buffer(5).contains(Point(i[2],i[3])) and not SL.buffer(-1).contains(shp(*i[1:])):
        b=shp(*i[1:]).bounds;m=i[:];m[2]=round(i[2]+max(0,X0+2-b[0])+min(0,X1-2-b[2]),1);m[3]=round(i[3]+max(0,Z0+2-b[1])+min(0,Z1-2-b[3]),1)
        q=shp(*m[1:]);oth=[shp(*k[1:]) for u,k in enumerate(its) if u!=t and k[0]==3 and abs(k[2]-m[2])<170 and abs(k[3]-m[3])<170]+[shp(*k[1:]) for k in keep if k[0]==3 and abs(k[2]-m[2])<170 and abs(k[3]-m[3])<170]
        g=1 if i[1] in('Tyres','Tree') else 7
        if any(q.buffer(g).intersects(o) for o in oth): lost.append(i[1])
        else: keep.append(m);moved+=1
        continue
    keep.append(i)
print('moved',moved,'lost',lost);d['items']=keep
fb=SL.buffer(10.8,join_style='mitre');n=len(d['fences']);d['fences']=[f for f in d['fences'] if not(f[0]==3 and LineString([f[1:3],f[3:5]]).intersects(fb))];print('fences out',n-len(d['fences']))
# fence round the scrapyard on the floor's own edge, with wide openings
import random;random.seed(5)
def side(a,b,gaps):
    a,b=np.array(a,float),np.array(b,float);Ld=np.hypot(*(b-a));k=int(Ld//20)
    for j in range(k):
        s0,s1=a+(b-a)*(j*20)/Ld,a+(b-a)*(j*20+20)/Ld;m=(j+.5)*20
        if any(g0<m<g1 for g0,g1 in gaps): continue
        sg=LineString([s0,s1]).buffer(3)
        if any(sg.intersects(shp(*i[1:])) for i in d['items'] if i[0]==3 and Zs.buffer(5).contains(Point(i[2],i[3]))): continue
        d['fences'].append([3,*[round(float(v),1) for v in(*s0,*s1)]])
n=len(d['fences']);e=2
side((X0+e,Z0+e),(X1-e,Z0+e),[(100,170),(330,400),(520,580)]);side((X0+e,Z1-e),(X1-e,Z1-e),[(60,130),(260,360),(480,560)]);side((X0+e,Z0+e),(X0+e,Z1-e),[(90,210)]);side((X1-e,Z0+e),(X1-e,Z1-e),[(40,130),(200,280)])
print('new fences',len(d['fences'])-n)
d['floors']=[[3,'Scrapyard',X0,Z0,X1,Z1]]
json.dump(d,open(p,'w'),separators=(',',':'))

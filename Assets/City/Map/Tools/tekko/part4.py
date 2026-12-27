import json,sys,random;sys.path.insert(0,'/home/claude/mid')
from base import *
from shapely import affinity
import pickle
random.seed(4)
p='/home/claude/car-game/Assets/City/Map/Data/tekko.json';d=json.load(open(p))
# 1. scrapyard: every gap between stacks is either closed (one pile) or wide enough for a car
X0,Z0,X1,Z1=d['floors'][0][2:6]
from scipy.interpolate import splprep,splev
def cur(P):
    t,_=splprep(np.array(P,float).T,s=0,k=3);return LineString(np.array(splev(np.linspace(0,1,80),t)).T)
CU=[cur([(-4364,3392),(-4270,3370),(-4190,3410),(-4110,3390),(-4040,3430),(-3960,3400),(-3870,3372),(-3770,3365)]),cur([(-4229,3242),(-4215,3310),(-4180,3400),(-4110,3470),(-4080,3520),(-4059,3572)]),cur([(-3999,3242),(-4030,3310),(-4040,3430),(-3950,3480),(-3920,3572)])]
K=unary_union([c.buffer(10.5) for c in CU])
SZ=dict(Workshop=(150,52),ScrapCrane=(105,60),Crusher=(34,22),Stack=(17,9),Cube=(30,20),Tyres=(9,9),Mast=(5,5),Tree=(16,16))
def shp(i):
    w,h=SZ.get(i[1],(20,20));return affinity.translate(affinity.rotate(box(-w/2,-h/2,w/2,h/2),-i[4],origin=(0,0)),i[2],i[3])
F_=box(X0+5,Z0+5,X1-5,Z1-5);inn=box(X0,Z0,X1,Z1)
ix=[k for k,i in enumerate(d['items']) if i[0]==3 and inn.contains(Point(i[2],i[3]))]
G={k:shp(d['items'][k]) for k in ix};ST=[k for k in ix if d['items'][k][1] in('Stack','Tyres')]
FN=unary_union([LineString([f[1:3],f[3:5]]).buffer(.8) for f in d['fences'] if f[0]==3 and inn.buffer(3).contains(Point(f[1],f[2]))])
lo,hi=2.6,12.5
def bad(k,q): return sum(1 for o in ix if o!=k and lo<q.distance(G[o])<hi)
print('tight before',sum(bad(k,G[k]) for k in ST)//2)
for rnd in range(6):
    for k in sorted(ST,key=lambda k:-bad(k,G[k])):
        if not bad(k,G[k]) and not G[k].intersects(K): continue
        i=d['items'][k]
        for t in range(6000):
            if t%2: # beside another stack: a pile
                o=d['items'][random.choice(ST)];a=o[4]+random.uniform(-9,9);r=math.radians(o[4]);u=random.choice([(0,10.6),(0,-10.6)]) if 1 else 0
                x=o[2]+math.sin(r)*u[1]+random.uniform(-1,1);z=o[3]+math.cos(r)*u[1]+random.uniform(-1,1)
            else: x,z,a=random.uniform(X0+12,X1-12),random.uniform(Z0+12,Z1-12),random.uniform(0,360)
            j=[3,i[1],round(x,1),round(z,1),round(a%360,1)];q=shp(j)
            if not F_.contains(q) or q.intersects(K) or q.distance(FN)<1: continue
            dd=[q.distance(G[o]) for o in ix if o!=k]
            if min(dd)<.5 or any(lo<v<hi for v in dd) or sum(v<lo for v in dd)>2: continue
            d['items'][k]=j;G[k]=q;break
left=[k for k in ST if bad(k,G[k])];print('tight after',sum(bad(k,G[k]) for k in ST)//2,len(left))
drop=[]
for k in sorted(left,key=lambda k:-bad(k,G[k])):
    if bad(k,G[k]): drop.append(k);ix.remove(k)
print('removed',len(drop),'stacks+tyres left',len(ST)-len(drop))
d['items']=[i for k,i in enumerate(d['items']) if k not in drop]
fr=inn.difference(unary_union([G[k] for k in ix]).buffer(6));print('free pieces',[round(g.area) for g in getattr(fr,'geoms',[fr])])
# 2. drift pad, diner and fuel stop on one smooth floor
D=(-2752,3284,-2394,3548)
d['floors']=[f for f in d['floors'] if f[0]!=4]+[[4,'Drift pad',*D]]
for i in d['items']:
    if i[0]==4 and i[1]=='Tree' and box(*D).buffer(14).contains(Point(i[2],i[3])):
        if i[2]>-2420: i[2]=-2374.0+random.uniform(0,6)
        else: i[2],i[3]=-2436+random.uniform(-6,6),3236.0
        i[2]=round(i[2],1);print('tree to',i[2:4])
json.dump(d,open(p,'w'),separators=(',',':'))

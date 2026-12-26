exec(open('floor3.py').read().split("X0,Z0,X1,Z1=SL.bounds")[0].replace("d=json.load(open(p))","d=json.load(open(p))",1))
import random;random.seed(9)
from scipy.interpolate import splprep,splev
X0,Z0,X1,Z1=SL.bounds
def cur(P):
    t,_=splprep(np.array(P,float).T,s=0,k=3);return LineString(np.array(splev(np.linspace(0,1,80),t)).T)
CU=[cur([(-4364,3392),(-4270,3370),(-4190,3410),(-4110,3390),(-4040,3430),(-3960,3400),(-3870,3372),(-3770,3365)]),cur([(-4229,3242),(-4215,3310),(-4180,3400),(-4110,3470),(-4080,3520),(-4059,3572)]),cur([(-3999,3242),(-4030,3310),(-4040,3430),(-3950,3480),(-3920,3572)])]
K=unary_union([c.buffer(9.5) for c in CU]);F_=box(X0+4,Z0+4,X1-4,Z1-4)
big=[i for i in d['items'] if i[0]==3 and i[1] not in('Stack','Tyres','Tree','Mast') and Zs.buffer(5).contains(Point(i[2],i[3]))]
for i in big: print(i[1],i[2],i[3],'clear of lanes',round(shp(*i[1:]).distance(unary_union(CU)),1))
hold=[];mv=[]
for i in d['items']:
    if i[0]==3 and i[1] in('Stack','Tyres','Mast','Tree','Cube') and Zs.buffer(5).contains(Point(i[2],i[3])) and shp(*i[1:]).intersects(K): mv.append(i)
    else: hold.append(i)
on=[shp(*i[1:]) for i in hold if i[0]==3 and Zs.buffer(5).contains(Point(i[2],i[3]))]
FN=[LineString([f[1:3],f[3:5]]).buffer(1) for f in d['fences'] if f[0]==3 and SL.buffer(5).contains(Point(f[1],f[2]))]
ok=0
for i in mv:
    for _ in range(3000):
        x,z,a=random.uniform(X0+12,X1-12),random.uniform(Z0+12,Z1-12),random.uniform(0,360);q=shp(i[1],x,z,a)
        if F_.contains(q) and not q.intersects(K) and all(q.distance(o)>8.5 for o in on) and all(q.distance(f)>4 for f in FN):
            on.append(q);hold.append([3,i[1],round(x,1),round(z,1),round(a,1)]);ok+=1;break
print('in the lanes',len(mv),'new place',ok);d['items']=hold
d['fences']=[f for f in d['fences'] if not(f[0]==3 and LineString([f[1:3],f[3:5]]).intersects(K.buffer(8)))]
json.dump(d,open(p,'w'),separators=(',',':'))
free_=SL.difference(unary_union(on).buffer(5.5));g=max(getattr(free_,'geoms',[free_]),key=lambda q:q.area);print('free for cars',round(g.area/SL.area,2),'reaches',[round(v) for v in g.bounds])

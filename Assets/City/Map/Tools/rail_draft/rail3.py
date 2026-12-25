# N4: second pass: the line over the middle of the north street and over the median of the south avenue, then height, supports, platforms, picture data
import rail2 as r, rail, numpy as np, json, math, pickle
from shapely.geometry import LineString,Point,Polygon
from shapely.ops import unary_union
ST=r.streets.buffer(.1)
pts=[]
for s in np.arange(0,r.LEN,20):
    c,t,n=r.at(s);A=np.arange(-80,81,1.);on=np.array([ST.contains(Point(c+n*a)) for a in A])
    runs=[];k=0
    while k<len(A):
        j=k
        while j+1<len(A) and on[j+1]==on[k]: j+=1
        runs.append((on[k],A[k],A[j],j-k+1));k=j+1
    if s<1580: o=[(u+v)/2 for q,u,v,w in runs if q and 58<w<72 and abs((u+v)/2)<14]
    elif s>2230: o=[(u+v)/2 for q,u,v,w in runs if not q and 12<w<52 and -80<u and v<80 and abs((u+v)/2)<45]
    else: o=[]
    pts.append((s,o[0] if o else None,tuple(c),tuple(n)))
print([(int(p[0]),None if p[1] is None else round(p[1])) for p in pts])
def side(lo,hi):
    q=[(p[0],p[1]) for p in pts if lo<=p[0]<=hi];kn=[x for x in q if x[1] is not None];s=np.array([x[0] for x in q]);co=np.polyfit([x[0] for x in kn],[x[1] for x in kn],5);v=np.interp(s,[x[0] for x in kn],[x[1] for x in kn])
    for _ in range(12): v=np.convolve(np.pad(v,2,'edge'),np.ones(5)/5,'valid')
    return [np.array(p[2])+np.array(p[3])*o for p,o in zip([p for p in pts if lo<=p[0]<=hi],v)]
a=side(0,1560);b=side(2240,3960)
da=a[-1]-a[-4];db=b[3]-b[0];da/=np.hypot(*da);db/=np.hypot(*db)
def make(R):
    u=np.linalg.solve(np.array([da,-db]).T,b[0]-a[-1]);X=a[-1]+da*u[0];th=math.acos(da@db);t=R*math.tan(th/2);s=X-da*t;m=np.array([-da[1],da[0]]);m*=np.sign(m@db);c=s+m*R
    arc=[c-m*R*math.cos(th*k/40)+da*R*math.sin(th*k/40) for k in range(41)];return LineString([p for p in a if (s-p)@da>10]+arc+[p for p in b if (p-arc[-1])@db>10])
for R in(150,175,200,225): l=make(R);print(R,round(l.length),[r.name(u)[:3] for u in r.nb if u.distance(l)<15])
l=make(175)
pickle.dump(l,open('l.pkl','wb'))

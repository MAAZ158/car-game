# Step 3 of the lake: island, bridge, lawn, stalls, boats, shore path, pagoda, small gates -> Data/lake_shore.json for BuildLakeShore.luau
from pk import *
import json,random
random.seed(4);R1=lambda v:round(float(v),1);T=F['T']
ST=[(l,w,i) for l,w,i,m in F['rd'] if i in F['STREET'] or i=='lake_loop_br1'];EDGE=unary_union([l.buffer(w/2+.6,cap_style=2) for l,w,i in ST]).boundary
def onedge(x,z): q=EDGE.interpolate(EDGE.project(Point(x,z)));return (q.x,q.y)
def smooth(l,step=8):
    l=l if isinstance(l,LineString) else LineString(l);n=max(1,round(l.length/step));p=[np.array(l.interpolate(k/n*l.length).coords[0]) for k in range(n+1)]
    for _ in range(2): p=[p[0]]+[(p[i-1]+2*p[i]+p[i+1])/4 for i in range(1,len(p)-1)]+[p[-1]]
    return p
P=[LineString(p.coords) for p in F['paths']]
cut=1520;main=LineString([P[0].interpolate(t).coords[0] for t in np.arange(0,cut+1,8)])
o3,o4=onedge(-3440,-2110),onedge(-3575,-2100);gate=onedge(-2322,-2706)
west=[o3]+[c for c in P[3].coords][1:];pag=[o4]+[c for c in P[4].coords if c[0]>-3695]+[(-3694,-2062),(-3697,-2045),(-3705,-2035)]
tor=[gate,(-2316,-2712),(-2319,-2690),(-2313,-2660),(-2305,-2630),(-2297,-2606),(-2291,-2580)]
car=P[1];lawn=[c for c in car.coords]+[(car.coords[-1][0]-1,main.interpolate(main.project(Point(car.coords[-1]))).y)]
isl=[(-2858,-1976),(-2856,-1986),(-2852,-1994)];toB=[(-2858,-1934),(-2859,-1920),(-2860,-1909)]
jet=(-2700,-1938);toJ=[(-2700,-1911),(-2700,-1932)]
paths=[('shore',main,8),('west',west,7),('pagoda',pag,8),('gates',tor,7),('lawn',lawn,9),('island',isl,8),('bridge',toB,9),('jetty',toJ,8)]
out=[];L=[];B=[];lines={}
for n,l,w in paths:
    p=smooth(l);lines[n]=LineString(p);out.append(dict(name=n,wide=w,p=[[R1(a),R1(b)] for a,b in p]))
allp=unary_union(list(lines.values()))
def clear(x,z,m): return all(math.hypot(t[0]-x,t[1]-z)>m+1.6*t[3] for t in T if abs(t[0]-x)<14) and sd(x,z)>3 and allp.distance(Point(x,z))>4.8
def beside(l,t,o):
    a,b=np.array(l.interpolate(max(0,t-2)).coords[0]),np.array(l.interpolate(min(l.length,t+2)).coords[0]);d=(b-a)/np.linalg.norm(b-a);n=np.array([-d[1],d[0]]);return np.array(l.interpolate(t).coords[0])+n*o,n
for n,l in lines.items():
    if n in('bridge','jetty','island'): continue
    side=1
    for t in np.arange(30,l.length-8,62 if n!='gates' else 40):
        for dt in(0,5,-5,10,-10):
            ok=False
            for s in(side,-side):
                p,_=beside(l,t+dt,s*6.5)
                if clear(*p,2): L.append([R1(p[0]),R1(p[1]),random.randrange(360),len(L)%2]);ok=True;break
            if ok: break
        side=-side
l=lines['shore']
for t in list(np.arange(100,l.length-30,186))+[l.length-6]:
    done=False
    for dt in(0,8,-8,16,-16,24,-24):
        if done or not 0<t+dt<=l.length: continue
        a,na=beside(l,t+dt,8);b,nb=beside(l,t+dt,-8);s=1 if sd(*a)<sd(*b) else -1      # the water's side; the bench stands on the other and looks across
        p,nn=beside(l,t+dt,-s*8)
        if clear(*p,2.5) and all(math.hypot(p[0]-q[0],p[1]-q[1])>8 for q in L): q=nn*s;B.append([R1(p[0]),R1(p[1]),round(float(q[0]),3),round(float(q[1]),3)]);done=True
g=lines['gates'];G=[]
for t in np.arange(20,g.length-6,13.5): p,n=beside(g,t,0);G.append([R1(p[0]),R1(p[1]),round(float(n[0]),3),round(float(n[1]),3)])
stalls=[[n,x,-1712.5] for n,x in zip(('Cart_Sushi','Cart_Soba','Cart_Oden','Cart_Sweets','Cart_IceCream','Cart_HotDog'),(-2852,-2825.5,-2811,-2797,-2782.5,-2764))]
mats=[[R1(a),R1(b),int(c),i%4,random.randint(0,2)] for i,(a,b,c) in enumerate(F['mats']) if allp.distance(Point(a,b))>8]
boats=[[-2692,-1950,4,1],[-2692.2,-1967,-3,1],[-2708,-1958,183,1],[-2655,-1925.5,20,0],[-2725,-1995,118,1]]   # last: 1 afloat, 0 pulled up on the shore
br=lines['shore'];wb=[br.interpolate(258),br.interpolate(296)]
gone=[[t[0],t[1]] for t in T if t[2]!=8 and (allp.distance(Point(t[0],t[1]))<3+1.6*t[3] or any(abs(t[0]-s[1])<7+t[3] and abs(t[1]-s[2])<4+t[3] for s in stalls))]
D=dict(level=WL,paths=out,lamps=L,benches=B,gates=G,stalls=stalls,mats=mats,boats=boats,jetty=[-2700,-1932,-1976,8],
 openings=[[-2672,-1687.1,20,0]]+[[R1(o[0]),R1(o[1]),5,1] for o in(o3,o4,gate)],car=[-2672,-1722,120,44],tea=[-2852,-2012],pagoda=[-3745,-2035],bridge=[-2858,-1955],plank=[R1(v) for q in wb for v in(q.x,q.y)],gone=[[R1(a),R1(b)] for a,b in gone])
if __name__=='__main__':
    s=json.dumps(D,separators=(',',':'));open('/home/claude/car-game/Assets/City/Map/Data/lake_shore.json','w').write(s)
    print(len(s),'lamps',len(L),'benches',len(B),'gates',len(G),'mats',len(mats),'gone',gone,D['openings'],'plank',D['plank'],[round(h(q.x,q.y),1) for q in wb])
    for b in boats: print('boat',b[:2],'depth',round(WL-h(b[0],b[1]),1))
    print('jetty depth',[(z,round(WL-h(-2700,z),1)) for z in range(-1932,-1980,-8)]);print('gate path slope',[round(h(*g.interpolate(t).coords[0])) for t in np.arange(0,g.length,12)])
    print('brook along the path',[(t,round(h(*br.interpolate(t).coords[0]),1)) for t in range(250,306,6)])

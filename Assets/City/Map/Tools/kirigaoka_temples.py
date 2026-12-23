# v5.3: level terraces for the temples and the pagoda, two shortcuts moved off dealership pads, lantern poles out of doorways
from kirigaoka_geo import *
M={m['id']:m for m in D['middles']}
if D['version']!='v5.2': raise SystemExit('expects v5.2')
# 1. shortcuts: turn out to the street through an existing gap instead of running under the pad
def route(mid,keep,new):
    p=[q for q in M[mid]['lane'] if keep(q)];p=p+new if mid=='M008' else new+p
    l=LineString(p)
    for _ in range(3):   # round the corners
        c=list(l.coords);o=[c[0]]
        for a,b in zip(c,c[1:]):
            a,b=np.array(a),np.array(b);o+=[tuple(a*.75+b*.25),tuple(a*.25+b*.75)] if np.hypot(*(b-a))>8 else [tuple(b)]
        l=LineString(o+[c[-1]])
    l=l.simplify(.6);M[mid]['lane']=[[round(v,1) for v in q] for q in l.coords];b=l.buffer(11)
    print(mid,'to houses',round(l.distance(HU)-11,1),'walls',round(l.distance(WU)-11,1),'pads',round(l.distance(PU)-11,1),'ends in street',[round(RU.distance(Point(q)),1) for q in(l.coords[0],l.coords[-1])],'points',len(l.coords),'min turn ok',max(abs((np.degrees(np.arctan2(*(np.array(c)-b)))-np.degrees(np.arctan2(*(np.array(b)-a)))+180)%360-180) for a,b,c in zip(l.coords,l.coords[1:],l.coords[2:])).round())
    M[mid]['trees']=[t for t in M[mid]['trees'] if l.distance(Point(t[:2]))>15]
route('M008',lambda q:q[1]>-1960,[[3104,-1978],[3088,-2004],[3066,-2013],[3024,-2013]])
route('M028',lambda q:q[0]>1950,[[1826,-2377.5],[1916,-2377.5]])
# 2. terraces: level with their highest corner (so nothing is cut into the hill), front to the south
T=[]
def terrace(i,mid,model,x,z,w,back,front,stairs,apron=12):
    a=[(x+sx*w/2,zz) for sx in(-1,1) for zz in(z-back,z+front)];y=max(Y(*p) for p in a)+.1
    zc=z+(front-back)/2;fy=Y(x,z+front)-.17;n=0
    while y-(n+1)>Y(x,z+front+1.6*(n+.5))-.17+.3: n+=1
    foot=box(x-w/2,z-back,x+w/2,z+front).union(box(x-stairs/2,z+front,x+stairs/2,z+front+1.6*n)).union(box(x-w/2,z-back-apron,x+w/2,z-back))
    g=MID[mid].buffer(.5)
    print(i,model,'y',round(y,2),'front wall',round(y-min(Y(*p) for p in a)+.17,1),'steps',n,'house',round(foot.distance(HU),1),'road',round(foot.distance(RU),1),'walls',round(foot.distance(WU),1),'outside court',round(foot.difference(g).area))
    M[mid]['trees']=[t for t in M[mid]['trees'] if foot.distance(Point(t[:2]))>9]
    T.append(dict(id=i,model=model,middle=mid,x=x,z=z,w=w,d=back+front,zc=round(zc,2),y=round(y,2),stairs=stairs,steps=n,apron=apron));return foot
t=D['temples']
t[1][1]=-2334.0
F=[terrace('T1','M001','Kiri_GrandTemple',*t[0][:2],121,45,57,44),terrace('T2','M011','Kiri_TempleHall',*t[1][:2],62,26,38,24),terrace('T3','M022','Kiri_TempleHall',*t[2][:2],62,26,38,24),
   terrace('T4','M050','Kiri_TempleHall',3341,-2375,50,21,23,20,5),terrace('T5','M011','Kiri_Pagoda',2668,-2303,62,31,33,16,8)]
t[1][1]=round(t[1][1],1);t[3]=[3341.0,-2375.0,33.6]
D['terraces']=T
D['kit'].update(Kiri_TempleHall=[50,42,39.3],Kiri_GrandTemple=[108.9,82.2,74.6],Kiri_Pagoda=[55.4,55.4,87.9])
if not D['kit']['Kiri_PlayerHome'][2]: D['kit']['Kiri_PlayerHome'][2]=21.4
for g in H['gates']:
    if g.get('temple'): n=np.array([g['nx'],g['nz']]);s=LineString([np.array([g['x'],g['z']])-n*4,np.array([g['x'],g['z']])+n*60]).buffer(13);print('gate',round(g['x']),round(g['z']),'to terrace',round(min(s.distance(f) for f in F),1),'house overlap',round(s.intersection(HU).area))
print('T2-T5 gap',F[1].distance(F[4]))
# 3. lantern strings: poles beside the houses' middles, not in front of the doors
L=LineString([r for r in K['roads'] if r['id']=='kg_014'][0]['pts']);solid=[Point(p[:2]) for k in('lamps','vending') for p in D[k]['kg_014']];lanes=unary_union([LineString(m['lane']).buffer(16) for m in D['middles'] if m['lane']]);oth=unary_union([v.buffer(6) for k,v in RD.items() if k!='kg_014'])
def poles(s,w):
    a=np.array(L.interpolate(s).coords[0]);e=np.array(L.interpolate(s+1).coords[0])-a;e/=np.hypot(*e);n=np.array([-e[1],e[0]]);return a,e,[a+n*i*(w/2+3) for i in(-1,1)]
def score(p):
    v=99
    for q,g in HB:
        if q[8]=='kg_014' and abs(q[2]-p[0])+abs(q[3]-p[1])<70:
            f=np.array(q[4:6]);r=np.array([-f[1],f[0]]);u=(p-np.array(q[2:4]))
            if 0<u@f<D['kit'][q[1]][1]/2+9: v=min(v,abs(u@r))
    return v if not lanes.contains(Point(p)) and not oth.contains(Point(p)) and min(Point(p).distance(o) for o in solid)>3 and HU.distance(Point(p))>.25 else -1
old=D['lanterns']['kg_014'];new=[];S=[L.project(Point(q[:2])) for q in old]
for s,q in zip(S,old):
    c=[(min(score(p) for p in poles(s+o,q[4])[2])-abs(o)*.12,o) for o in np.arange(-24,24.5,1) if 20<s+o<L.length-20 and all(abs(s+o-L.project(Point(k[:2])))>36 for k in new)]
    b,o=max(c);a,e,p=poles(s+o,q[4]);new.append([*(round(float(v),3) for v in(*a,*e)),q[4]]);print('string moved',int(o),'pole to nearest door line',round(min(score(k) for k in p),1),'was',round(min(score(k) for k in poles(s,q[4])[2]),1))
D['lanterns']['kg_014']=new
D['version']='v5.3';json.dump(D,open('kirigaoka_buildings.json','w'),separators=(',',':'))
json.dump(T,open('/tmp/terr.json','w'))

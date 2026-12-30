# Hanamori streets: loose sakura groups between forest_rd and the coast highway. Plan -> Data/hanamori_streets.json for BuildHanamoriStreets.luau, plan.pkl for the picture
import sys,pickle,json;sys.path.insert(0,'/home/claude/kita')
from kbase import *
from scipy.ndimage import gaussian_filter
rng=random.Random(31);random.seed(31);R1=lambda v:round(float(v),1);G=lambda x,z:float(gy(x,z))
rd={r['id']:r for r in R if len(r['points'])>1};ln=lambda i:LineString([(a[0],a[-1]) for a in rd[i]['points']])
BX=(262,3200,4396,3958);AX=box(*BX);OUR=['hm_1','hm_2','hm_3','hm_4','hm_5','r6_access']
allr=unary_union([ln(i).buffer(rd[i]['width']/2) for i in rd if i not in('ring','ring_cross_s') and not i.startswith('south_tun') and ln(i).intersects(AX.buffer(150))]+[Point(3325,3452).buffer(48)])
ours=unary_union([ln(i).buffer(24) for i in OUR]+[Point(3325,3452).buffer(48)]);tun=unary_union([ln(i).buffer(46) for i in('south_tun_a','south_tun_b')])
mk=json.load(open(D+'markers.json'));plots=[];homes=[]
for p in mk['dealership_plots']+(mk['dealership_plots_after_osm'] if isinstance(mk.get('dealership_plots_after_osm'),list) else []):
    x,_,z=p['pos']
    if AX.buffer(150).contains(Point(x,z)):
        l=np.array(p['look'])[[0,2]];l=l/np.hypot(*l);n=np.array([-l[1],l[0]]);c=np.array([x,z]);f=lambda a,b:tuple(c+l*a+n*b)
        plots.append(Polygon([f(-60,-55),f(-60,55),f(125,55),f(125,-55)]))
for s in mk['spawns']:
    if AX.buffer(80).contains(Point(s['pos'][0],s['pos'][2])): homes.append(Point(s['pos'][0],s['pos'][2]).buffer(62))
HF=json.load(open(D+'hanamori_forest.json'));AV=[t for t in HF['trees'] if t[1]<3998]
# places
PC=(1510,3706);LEVEL=12.0
def shore(a): return 62+9*math.sin(a+1)+7*math.sin(2*a+.4)+5*math.sin(3*a+2.2)+2.5*math.sin(7*a)
def ps(x,z): # distance to the pond's shore, positive on land; the pond is flattened north to south
    dx,dz=x-PC[0],(z-PC[1])/.66;r=math.hypot(dx,dz);return (r-shore(math.atan2(dz,dx)))*.8
POND=Polygon([(PC[0]+shore(a)*math.cos(a),PC[1]+shore(a)*math.sin(a)*.66) for a in np.linspace(0,2*math.pi,90)[:-1]])
GL=(566,3742);glade=affinity.scale(Point(GL).buffer(1),50,42)
mx=2735;e=ln('hm_1');zc=e.interpolate(e.project(Point(mx,3520))).y;LOT=(mx,round(zc+24+12+21,1),116,42);lot=box(LOT[0]-58,LOT[1]-21,LOT[0]+58,LOT[1]+21);mouth=box(mx-22,zc,mx+22,LOT[1])
def sp(p): return LineString(spl(p,60))
TR=[('west',sp([(330,3632),(420,3680),(520,3712),(600,3700),(690,3668),(773,3676)]),6),('pond',sp([(1312,3622),(1370,3650),(1400,3712),(1430,3764),(1510,3782),(1590,3764),(1640,3712),(1690,3672),(1722,3668)]),7),('meet',sp([(2735,3602),(2731,3640),(2700,3700),(2620,3750),(2560,3800),(2480,3872),(2404,3880)]),6),('east',sp([(2800,3640),(2880,3720),(2960,3760),(3040,3790)]),6),('home',sp([(3352,3640),(3400,3680),(3461,3690)]),6)]
trl=unary_union([l.buffer(w/2+3) for _,l,w in TR])
hard=unary_union([allr.buffer(8),tun,lot.buffer(6),mouth.buffer(4)]+[p.buffer(8) for p in plots]+homes);no=unary_union([hard,POND.buffer(5),glade,trl]);pn=prep(no);pa=prep(AX)
sm=lambda s,k:(lambda q:(q-q.min())/(q.max()-q.min()))(gaussian_filter(np.random.RandomState(k).randn(200,1040),s));soil,kind,tone=sm(11,5),sm(24,9),sm(20,2)
F_=lambda A,x,z:float(A[min(199,max(0,int((z-3190)/4))),min(1039,max(0,int((x-250)/4)))])
T=[[GL[0],GL[1],8,1.25,40,0,0,1,1,1,'old']]
for a,sz,to in((2.5,1.25,None),(5.6,1.1,None)): # lean over the water
    x,z=PC[0]+(shore(a)+7)*math.cos(a),PC[1]+(shore(a)+7)*math.sin(a)*.66;to=math.degrees(math.atan2(PC[1]-z,PC[0]-x));T.append([R1(x),R1(z),7,sz,int(180-to)%360,0,int(to)%360,1,1,1,'pond'])
for size,tries in((1.4,1800),(1.08,5200),(.78,7000),(.5,4500)):
    for _ in range(tries):
        x,z=rng.uniform(BX[0]+6,BX[2]-6),rng.uniform(BX[1]+6,BX[3]-14)
        if pn.contains(Point(x,z)): continue
        d=ours.distance(Point(x,z));south=np.clip((z-3560)/250,0,1);den=F_(soil,x,z)+.10*south+(.06 if d<40 else 0)-(.05 if z<3540 else 0)   # loose groups, closing up towards the coast forest
        if rng.random()>max(0,(den-.50)*4.6): continue
        sz=size*rng.uniform(.86,1.17)
        if any(math.hypot(x-t[0],z-t[1])<17*(sz+t[3])*(.5 if size<.6 else .66) for t in T if abs(t[0]-x)<45) or any(math.hypot(x-t[0],z-t[1])<13*(sz+t[3]) for t in AV if abs(t[0]-x)<60): continue
        c=F_(kind,x,z)+rng.gauss(0,.03);k=4 if c<.2 else 5 if rng.random()<.03 else rng.choice([1,1,2,2,3])
        dx=sum((x-t[0])/max(9,math.hypot(x-t[0],z-t[1]))**2 for t in T if abs(t[0]-x)<45 and t[3]>sz*.8);dz=sum((z-t[1])/max(9,math.hypot(x-t[0],z-t[1]))**2 for t in T if abs(t[0]-x)<45 and t[3]>sz*.8);le=min(9,60*math.hypot(dx,dz))*rng.uniform(.4,1) if k!=4 else 0
        to=math.degrees(math.atan2(dz,dx))%360;v=F_(tone,x,z)+rng.gauss(0,.13);near=int(k!=4 and k!=5 and size>.6 and (d<34 or lot.distance(Point(x,z))<30 or POND.distance(Point(x,z))<26 or glade.distance(Point(x,z))<14) and rng.random()<.72)
        if near and rng.random()<.42: k=6
        T.append([R1(x),R1(z),k,round(sz,2),rng.randrange(360),R1(le),int(to),1 if v<.45 else 2 if v<.68 else 3,near,int(near or d<75),'grown'])
print('trees',len(T),np.bincount([t[2] for t in T]),'near pairs',sum(t[8] for t in T))
FULL={1:6874,2:7098,3:6662,6:8430,7:7730,8:13918};LO={1:1772,2:1800,3:1704,4:1450,5:1200,6:2336,7:2194,8:3084}
lim=lambda o:1800 if o[2]==8 else 900 if o[9] else 320 if o[3]<.55 else 520
A=np.array([[o[0],o[1],lim(o),FULL.get(o[2],0) if o[8] else 0,LO[o[2]],210+45*o[3]] for o in T]+[[o[0],o[1],1300,5600,1700,300] for o in AV]);W_=[]
for x in range(300,4400,150):
    for z in(3300,3540,3750,3960): d=np.hypot(A[:,0]-x,A[:,1]-z);v=d<A[:,2];q=(d<A[:,5])&(A[:,3]>0);W_.append((int((np.where(q,A[:,3],A[:,4])*v).sum()),int(v.sum()),x,z))
W_.sort(reverse=True);print('triangles all round, with the avenue: worst',W_[:2],'median',W_[len(W_)//2][:2])
# ground: soft mounds (weight 0..9 on a grid of 8) and the pond (heights on a grid of 4)
flat=unary_union([hard,trl,box(0,3905,5000,4100)]);ed=prep(flat);NX,NZ=(BX[2]-BX[0])//8+1,(BX[3]-BX[1])//8+1;rows=[]
for j in range(NZ):
    q=''
    for i in range(NX):
        p=Point(BX[0]+i*8+4,BX[1]+j*8+4);d=0 if ed.contains(p) else flat.distance(p);w=np.clip((d-6)/34,0,1);w*=np.clip((ps(p.x,p.y)-14)/30,0,1)*np.clip((glade.distance(p)+8)/20,.3,1);q+=str(int(round(9*w)))
    rows.append(q)
x0,z0,n,m=1400,3632,56,38;nz=gaussian_filter(np.random.RandomState(6).randn(m,n),1.4);nz/=nz.std();ph=[]
for j in range(m):
    for i in range(n):
        x,z=x0+i*4+2,z0+j*4+2;s=ps(x,z);h=G(x,z)
        if s<0: d=-s;y=LEVEL-.5-2.2*(1-math.exp(-d/9))-3.6*np.clip((d-15)/18,0,1)**1.3+.28*nz[j,i]          # a shelf of two studs where the light plays, then the deep
        else: y=max(h,LEVEL+min(1.5,.35+s*.13)+.18*nz[j,i]) if s<22 else h
        ph.append(R1(y) if s<24 else 0)
sh=[]
for a in np.arange(0,6.28,.13):
    r=shore(a);at=lambda k:(PC[0]+(r+k)*math.cos(a),PC[1]+(r+k)*math.sin(a)*.66);u=rng.random()
    if u<.30:
        for _ in range(rng.choice([1,2,3])): x,z=at(rng.uniform(-3,2.5));sh.append([1,rng.choice([1,2,3]),R1(x+rng.uniform(-4,4)),R1(z+rng.uniform(-3,3)),round(rng.uniform(.35,1.05),2),rng.randrange(360)])
    elif u<.62: 
        for _ in range(2): x,z=at(rng.uniform(-5,-1));sh.append([2,rng.choice([1,2]),R1(x),R1(z),round(rng.uniform(.8,1.3),2),rng.randrange(360)])
    elif u<.78: x,z=at(rng.uniform(-22,-10));sh.append([3,1,R1(x),R1(z),round(rng.uniform(.7,1.2),2),rng.randrange(360)])
tf=lambda x,z,m:all(math.hypot(t[0]-x,t[1]-z)>m+2.2*t[3] for t in T if abs(t[0]-x)<18)
k=0
while k<34:
    x,z=rng.uniform(BX[0]+20,BX[2]-20),rng.uniform(BX[1]+20,BX[3]-60)
    if not pn.contains(Point(x,z)) and tf(x,z,6): sh.append([1,rng.choice([1,2,2,3]),R1(x),R1(z),round(rng.uniform(.5,1.4),2),rng.randrange(360)]);k+=1
# middle lines, hedges, lanterns
lines=[];bush=[];lamp=[];fr=lambda x,z,m=3.2:allr.distance(Point(x,z))>m and tf(x,z,1) and not lot.buffer(3).contains(Point(x,z)) and not mouth.buffer(4).contains(Point(x,z)) and not tun.contains(Point(x,z)) and trl.distance(Point(x,z))>1 and not any(q.buffer(4).contains(Point(x,z)) for q in plots) and ps(x,z)>5
for i in OUR:
    g=ln(i).intersection(AX);O=prep(unary_union([ln(j).buffer(rd[j]['width']/2+4) for j in rd if j!=i and j not in('ring','ring_cross_s') and not j.startswith('south_tun') and ln(j).intersects(AX.buffer(150))]))
    q=lambda t:np.array(g.interpolate(min(max(t,0),g.length)).coords[0])
    for t in np.arange(20,g.length-20,30):
        a,b=q(t-5),q(t+5)
        if not O.contains(Point(a)) and not O.contains(Point(b)): lines.append([R1(v) for v in(*a,*b)])
    for sg in(-1,1):
        t=rng.uniform(20,60)
        while t<g.length-25:
            d=q(t+4)-q(t-4);d/=np.hypot(*d);nr=np.array([-d[1],d[0]])*sg;b0=q(t)+nr*24;yaw=round(math.degrees(math.atan2(-d[1],d[0])))%360;c=rng.random()
            P=[(b0+nr*rng.uniform(4.6,6)+d*15.7*j,1,yaw,rng.uniform(.85,1.05)) for j in range(rng.choice([1,1,2]))] if c<.34 else [(b0+nr*rng.uniform(5,12)+d*rng.uniform(-9,9),2 if c<.55 else 3,rng.randrange(360),rng.uniform(.75,1.3)) for j in range(rng.choice([1,2,3]))]
            for pt,kk,y,s in P:
                if fr(*pt) and (kk>1 or fr(*(pt+d*7),3) and fr(*(pt-d*7),3)): bush.append([R1(pt[0]),R1(pt[1]),kk,y,round(s,2)])
            t+=rng.uniform(80,190)
    for nn,t in enumerate(np.arange(55,g.length-40,165)):
        sg=1 if nn%2 else -1
        for dt in(0,9,-9,18,-18,27,-27):
            d=q(t+dt+4)-q(t+dt-4);d/=np.hypot(*d);nr=np.array([-d[1],d[0]])*sg;pt=q(t+dt)+nr*28.6
            if fr(*pt,3.5): lamp.append([R1(pt[0]),R1(pt[1]),round(math.degrees(math.atan2(nr[0],nr[1])))%360,int(nn%4<2)]);break
bench=[];paths=[]
for name,l,w in TR:
    paths.append(dict(wide=w,p=[[R1(v) for v in l.interpolate(t).coords[0]] for t in np.linspace(0,l.length,max(2,round(l.length/8)))]))
    for nn,t in enumerate(np.arange(26,l.length-14,58)):
        for sg in(1,-1):
            a,b=np.array(l.interpolate(t-2).coords[0]),np.array(l.interpolate(t+2).coords[0]);d=(b-a)/np.hypot(*(b-a));pt=(a+b)/2+np.array([-d[1],d[0]])*sg*(w/2+2.4)
            if tf(*pt,1.5) and not hard.contains(Point(pt)) and ps(*pt)>2: lamp.append([R1(pt[0]),R1(pt[1]),rng.randrange(360),nn%2]);break
for x,z,tx,tz in((GL[0]-24,GL[1]+17,*GL),(GL[0]+27,GL[1]+12,*GL),(GL[0]+4,GL[1]-33,*GL),(1452,3778,*PC),(1560,3780,*PC),(1406,3690,*PC)):
    v=np.array([tx-x,tz-z]);v=v/np.hypot(*v);bench.append([x,z,round(float(v[0]),3),round(float(v[1]),3)])
fall=[]
for t in T:
    if t[2] not in(4,5) and t[9] and t[3]>.8 and all(math.hypot(t[0]-f[0],t[1]-f[1])>105 for f in fall): fall.append([t[0],t[1],round(24*min(t[3],1.5))])
Dt=dict(box=list(BX),level=LEVEL,pond=dict(x=x0,z=z0,nx=n,nz=m,h=ph,mid=list(PC)),mounds=dict(cell=8,rows=rows,height=4.2),trees=[t[:10] for t in T],shore=sh,bush=bush,lamp=lamp,lines=lines,fall=fall,circles=[],roads=OUR,paths=paths,bench=bench,lot=list(LOT))
s=json.dumps(Dt,separators=(',',':'));open(D+'hanamori_streets.json','w').write(s)
print('chars',len(s),'shore',np.bincount([q[0] for q in sh]),'bush',len(bush),'lamp',len(lamp),'lit',sum(q[3] for q in lamp),'bench',len(bench),'fall',len(fall),'lines',len(lines),'lot',LOT)
pickle.dump(dict(T=T,AV=AV,allr=allr,ours=ours,tun=tun,plots=plots,homes=homes,POND=POND,glade=glade,lot=lot,mouth=mouth,TR=TR,GL=GL,sh=sh,rows=rows,BX=BX,LOT=LOT,PC=PC),open('plan.pkl','wb'))
print('ground at the pond rim',[round(G(PC[0]+shore(a)*math.cos(a),PC[1]+shore(a)*math.sin(a)*.66),1) for a in np.arange(0,6.28,.7)])

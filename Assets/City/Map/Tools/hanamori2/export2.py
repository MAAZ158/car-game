# Hanamori II -> Data/hanamori_2.json for BuildHanamori2.luau. Road line, lookout, cascade, stairs, glade, grown trees. Uses the line and heights of plan.py
import sys,pickle,json;sys.path.insert(0,'/home/claude/kita')
from kbase import *
from scipy.ndimage import gaussian_filter
rng=random.Random(12);G=lambda x,z:float(gy(min(4744,x),z));R1=lambda v:round(float(v),1)
F=pickle.load(open('plan.pkl','rb'));p,Y=F['p'],F['Y'];rd={r['id']:r for r in R if len(r['points'])>1};ln=lambda i:LineString([(a[0],a[-1]) for a in rd[i]['points']])
BX=(3745,-2640,4738,-560);AX=box(*BX);OUR=['h2_1','h2_2','hanamori_rd'];W=44
h21=ln('h2_1').buffer(23.2);keep=[i for i in range(len(p)) if not h21.contains(Point(p[i]))];p,Y=p[keep[0]:keep[-1]+1],Y[keep[0]:keep[-1]+1];HP=LineString(p)
near=[i for i in rd if ln(i).intersects(AX.buffer(150)) and not i.startswith('south_tun')]
allr=unary_union([ln(i).buffer(rd[i]['width']/2) for i in near]);ROADS=allr.union(HP.buffer(W/2))
at=lambda x,k:sorted([i for i in range(len(p)-1) if (p[i][0]-x)*(p[i+1][0]-x)<=0],key=lambda i:p[i][1])[k]
# lookout: parking terrace just below the first lane
i1=at(4170,0);LOT=(4170,R1(p[i1][1]+22+7+28),124,56);lot=box(LOT[0]-62,LOT[1]-28,LOT[0]+62,LOT[1]+28);mouth=box(LOT[0]-22,LOT[1]-40,LOT[0]+22,LOT[1]);OLD=(4078,-2118)
# stairs: down from the lookout, gaps at the lanes
st=LineString(spl([(4170,LOT[1]+30),(4176,-2085),(4204,-2062),(4216,-2030),(4220,-1960),(4218,-1880),(4216,-1800),(4214,-1700),(4210,-1620),(4204,-1550),(4196,-1480),(4191,-1426)],80));HB=HP.buffer(W/2+1.1)
parts=[g for g in getattr(st.difference(HB),'geoms',[st.difference(HB)]) if g.length>12];stairs=[[[R1(v) for v in g.interpolate(t).coords[0]] for t in np.linspace(0,g.length,max(2,round(g.length/6)))] for g in parts]
X=st.intersection(HB.boundary);openings=[[R1(q.x),R1(q.y)] for q in getattr(X,'geoms',[X])]
# cascade: two basins in each of four strips between the lanes
bas=[];falls=[];X4=[4284,4280,4270,4256]
for k,x in enumerate(X4):
    a,b=at(x,k),at(x,k+1);zn,zs=p[a][1]+22.6,p[b][1]-22.6;yn,ys=Y[a],Y[b];m=(zn+zs)/2;zu,zl=m-17.5,m+17.5;up=min(G(x,zu)-1,yn-3.5);lo=min(G(x,zl)-1,up-3.5);lo=max(lo,min(up-3.5,ys+1.5))
    bas+=[[x,R1(zu),17,12,R1(up)],[x+3,R1(zl),19,12,R1(lo)]];falls.append([x,R1(zu),R1(zl),R1(up),R1(lo),R1(yn),R1(ys),R1(zn),R1(zs)])
PO=[affinity.scale(Point(q[0],q[1]).buffer(1),q[2],q[3]) for q in bas]
glade=affinity.rotate(affinity.scale(Point(4185,-870).buffer(1),70,42),12);trs=[LineString(spl([(4110,-1140),(4090,-1060),(4150,-960),(4190,-880),(4270,-820),(4300,-740),(4262,-668)],60)),LineString(spl([(3988,-900),(4050,-890),(4125,-878)],40))]
D19=box(4170,-1378,4300,-1235);trl=unary_union([t.buffer(6) for t in trs])
hard=unary_union([allr.buffer(9),HP.buffer(W/2+9),D19.buffer(10),lot.buffer(8),mouth]);no=unary_union([hard,st.buffer(7),*[q.buffer(9) for q in PO],*[box(f[0]-9,f[7],f[0]+9,f[8]) for f in falls],glade,trl]);pn,pa=prep(no),prep(AX)
sm=lambda s,k:(lambda q:(q-q.min())/(q.max()-q.min()))(gaussian_filter(np.random.RandomState(k).randn(700,320),s));soil,kind,tone=sm(15,3),sm(24,8),sm(20,2);F_=lambda A,x,z:float(A[min(699,max(0,int((z+2700)/4))),min(319,max(0,int((x-3700)/4)))])
T=[[OLD[0],OLD[1],8,1.35,60,0,0,1,1,1]];ourl=unary_union([ln(i).buffer(rd[i]['width']/2) for i in OUR]+[HP.buffer(22)])
for size,tries in((1.35,1500),(1.05,4200),(.77,6500),(.5,4600)):
    for _ in range(tries):
        x,z=rng.uniform(3752,4732),rng.uniform(-2632,-566)
        if pn.contains(Point(x,z)): continue
        d=ourl.distance(Point(x,z));den=F_(soil,x,z)+(.18 if HP.distance(Point(x,z))<56 else 0)
        if rng.random()>max(0,(den-.345)*2.6): continue
        sz=size*rng.uniform(.86,1.17)
        if any(math.hypot(x-t[0],z-t[1])<17.5*(sz+t[3])*(.55 if size<.6 else .69) for t in T if abs(t[0]-x)<48): continue
        c=F_(kind,x,z)+rng.gauss(0,.04);hh=(G(x,z)-60)/130+rng.gauss(0,.12)+(F_(tone,x,z)-.5)*.6;k=4 if c<.2 else 9 if c>.86 else 5 if rng.random()<.02 else rng.choice([1,1,2,2,3])
        s1=G(x-6,z)-G(x+6,z);s2=G(x,z-6)-G(x,z+6);le=min(8,1.6*math.hypot(s1,s2))*rng.uniform(.3,1) if k not in(4,9) else 0;to=math.degrees(math.atan2(s2,s1))%360          # towards the light, down the slope
        nr=int(k not in(4,5,9) and size>.6 and (d<30 or lot.distance(Point(x,z))<26) and rng.random()<.62)
        if nr and rng.random()<.45: k=6
        T.append([R1(x),R1(z),k,round(sz,2),rng.randrange(360),R1(le),int(to),1 if hh>.60 else 2 if hh>.16 else 3,nr,int(nr or d<75)])
print('trees',len(T),np.bincount([t[2] for t in T]),'pairs',sum(t[8] for t in T))
FULL={1:6874,2:7098,3:6662,6:8430,7:7730,8:13918};LO={1:1772,2:1800,3:1704,4:1450,5:1200,6:2336,7:2194,8:3084,9:1500};lim=lambda o:1800 if o[2]==8 else 800 if o[9] else 300 if o[3]<.55 else 460
A=np.array([[o[0],o[1],lim(o),FULL.get(o[2],0) if o[8] else 0,LO[o[2]],210+45*o[3]] for o in T]);wr=[]
for x in range(3800,4700,100):
    for z in range(-2600,-560,150): d=np.hypot(A[:,0]-x,A[:,1]-z);v=d<A[:,2];q=(d<A[:,5])&(A[:,3]>0);wr.append((int((np.where(q,A[:,3],A[:,4])*v).sum()),x,z))
print('triangles worst',sorted(wr)[-1])
flat=unary_union([hard,st.buffer(5),trl,*[q.buffer(16) for q in PO],*[box(f[0]-16,f[7],f[0]+16,f[8]) for f in falls],glade.buffer(-6)]);ed=prep(flat);NX,NZ=(BX[2]-BX[0])//8+1,(BX[3]-BX[1])//8+1;rows=[]
for j in range(NZ):
    q=''
    for i in range(NX): P_=Point(BX[0]+i*8+4,BX[1]+j*8+4);d=0 if ed.contains(P_) else flat.distance(P_);q+=str(int(round(9*np.clip((d-6)/30,0,1))))
    rows.append(q)
tf=lambda x,z,m:all(math.hypot(t[0]-x,t[1]-z)>m+2.2*t[3] for t in T if abs(t[0]-x)<18)
sh=[]
for q in bas: # rocks round every basin, reeds and lilies in the wider lower ones; last: the water's level
    for a in np.arange(0,6.28,.42):
        for _ in range(2 if rng.random()<.5 else 1):
            if rng.random()<.80 and not abs(math.cos(a))<.30: r=rng.uniform(1.0,1.22);sh.append([1,rng.choice([1,2,3]),R1(q[0]+q[2]*r*math.cos(a)),R1(q[1]+q[3]*r*math.sin(a)),round(rng.uniform(.35,.95),2),rng.randrange(360),q[4]])
    if q[2]==19:
        for s in(-1,1):
            for _ in range(2): a=rng.uniform(-.5,.5);sh.append([2,rng.choice([1,2]),R1(q[0]+s*q[2]*.86*math.cos(a)),R1(q[1]+q[3]*.86*math.sin(a)),round(rng.uniform(.6,.9),2),rng.randrange(360),q[4]])
        sh.append([3,1,R1(q[0]+rng.choice([-7,7])),R1(q[1]+2),.55,rng.randrange(360),q[4]])
k=0
while k<46:
    x,z=rng.uniform(3760,4725),rng.uniform(-2620,-580)
    if not pn.contains(Point(x,z)) and tf(x,z,6): sh.append([1,rng.choice([1,2,2,3]),R1(x),R1(z),round(rng.uniform(.6,1.7),2),rng.randrange(360),-100]);k+=1
lines=[];bush=[];lamp=[]
fr=lambda x,z,m=3.2:ROADS.distance(Point(x,z))>m and tf(x,z,1) and not D19.buffer(5).contains(Point(x,z)) and not lot.buffer(3).contains(Point(x,z)) and not mouth.buffer(4).contains(Point(x,z)) and st.distance(Point(x,z))>6 and trl.distance(Point(x,z))>1 and all(q.distance(Point(x,z))>5 for q in PO) and all(not box(f[0]-11,f[7],f[0]+11,f[8]).contains(Point(x,z)) for f in falls) and AX.contains(Point(x,z))
for i in OUR+['hanazaka']:
    g=HP if i=='hanazaka' else ln(i).intersection(AX);g=max(g.geoms,key=lambda q:q.length) if hasattr(g,'geoms') else g;w=W if i=='hanazaka' else rd[i]['width'];O=prep(unary_union([ln(j).buffer(rd[j]['width']/2+4) for j in near if j!=i]+([] if i=='hanazaka' else [HP.buffer(26)])))
    q=lambda t:np.array(g.interpolate(min(max(t,0),g.length)).coords[0])
    for t in np.arange(20,g.length-20,30):
        a,b=q(t-5),q(t+5)
        if not O.contains(Point(a)) and not O.contains(Point(b)): lines.append([R1(v) for v in(*a,*b)])
    for sg in(-1,1):
        t=rng.uniform(20,60)
        while t<g.length-25:
            d=q(t+4)-q(t-4);d/=np.hypot(*d);nr=np.array([-d[1],d[0]])*sg;b0=q(t)+nr*w/2;yaw=round(math.degrees(math.atan2(-d[1],d[0])))%360;c=rng.random()
            P_=[(b0+nr*rng.uniform(4.6,6),1,yaw,rng.uniform(.85,1.05))] if c<.25 else [(b0+nr*rng.uniform(5,11)+d*rng.uniform(-9,9),2 if c<.5 else 3,rng.randrange(360),rng.uniform(.75,1.3)) for j in range(rng.choice([1,2,3]))]
            for pt,kk,yy,s in P_:
                if fr(*pt) and (kk>1 or fr(*(pt+d*7),3) and fr(*(pt-d*7),3)): bush.append([R1(pt[0]),R1(pt[1]),kk,yy,round(s,2)])
            t+=rng.uniform(80,180)
    for nn,t in enumerate(np.arange(50,g.length-30,120 if i=='hanazaka' else 165)):
        sg=1 if nn%2 else -1
        for dt in(0,9,-9,18,-18,27,-27):
            d=q(t+dt+4)-q(t+dt-4);d/=np.hypot(*d);nr=np.array([-d[1],d[0]])*sg;pt=q(t+dt)+nr*(w/2+4.6)
            if fr(*pt,3.5): lamp.append([R1(pt[0]),R1(pt[1]),round(math.degrees(math.atan2(nr[0],nr[1])))%360,int(nn%4<2)]);break
for l_,o,step in[(g,6.2,44) for g in parts]+[(t,5.2,60) for t in trs]:
    for nn,t in enumerate(np.arange(12,l_.length-8,step)):
        a,b=np.array(l_.interpolate(max(0,t-2)).coords[0]),np.array(l_.interpolate(t+2).coords[0]);d=(b-a)/np.hypot(*(b-a))
        for sg in((1,-1) if nn%2 else (-1,1)):
            pt=(a+b)/2+np.array([-d[1],d[0]])*sg*o
            if tf(*pt,1) and not hard.contains(Point(pt)) and all(q.distance(Point(pt))>4 for q in PO): lamp.append([R1(pt[0]),R1(pt[1]),rng.randrange(360),nn%2]);break
bench=[]
for x,z,tx,tz in((OLD[0]+26,OLD[1]+14,OLD[0]+26,OLD[1]+60),(OLD[0]-24,OLD[1]+16,OLD[0]-24,OLD[1]+60),(4150,-900,4190,-868),(4215,-838,4185,-870),(4232,-880,4185,-870),(bas[1][0]-27,bas[1][1],bas[1][0],bas[1][1]),(bas[5][0]-27,bas[5][1],bas[5][0],bas[5][1])):
    v=np.array([tx-x,tz-z]);v=v/np.hypot(*v)
    if tf(x,z,1.5) and not hard.contains(Point(x,z)): bench.append([R1(x),R1(z),round(float(v[0]),3),round(float(v[1]),3)])
mats=[]
for _ in range(400):
    a,r=rng.uniform(0,6.28),rng.uniform(.1,.85)**.5;x,z=4185+62*r*math.cos(a),-870+34*r*math.sin(a)
    if len(mats)<12 and glade.contains(Point(x,z)) and trl.distance(Point(x,z))>7 and all(math.hypot(x-m[0],z-m[1])>15 for m in mats) and all(math.hypot(x-b[0],z-b[1])>8 for b in bench): mats.append([R1(x),R1(z),rng.randrange(360),len(mats)%4])
fall=[]
for t in T:
    if t[2] not in(4,5,9) and t[9] and t[3]>.8 and all(math.hypot(t[0]-f[0],t[1]-f[1])>105 for f in fall): fall.append([t[0],t[1],round(24*min(t[3],1.5))])
road=[[R1(a[0]),R1(a[1]),round(float(y),2)] for a,y in zip(p,Y)]
D_=dict(box=list(BX),level=-100,road=road,wide=W,basins=bas,falls=falls,mounds=dict(cell=8,rows=rows,height=3.6),trees=T,shore=sh,bush=bush,lamp=lamp,lines=lines,fall=fall,circles=[],roads=OUR+['hanazaka'],paths=[dict(wide=6,p=[[R1(v) for v in t.interpolate(u).coords[0]] for u in np.linspace(0,t.length,round(t.length/8))]) for t in trs],stairs=stairs,openings=openings,bench=bench,mats=mats,lot=list(LOT))
s=json.dumps(D_,separators=(',',':'));open(D+'hanamori_2.json','w').write(s)
print('chars',len(s),'road pts',len(road),'stairs',[len(q) for q in stairs],'openings',openings,'shore',np.bincount([q[0] for q in sh]),'bush',len(bush),'lamp',len(lamp),'lit',sum(q[3] for q in lamp),'bench',len(bench),'mats',len(mats),'fall',len(fall),'lines',len(lines),LOT)
for f in falls: print('fall',f,'ground upper',R1(G(f[0],f[1])),'lower',R1(G(f[0],f[2])))
gr=np.gradient(Y)/4;print('grade max',np.abs(gr).max(),'start',p[0],Y[0],'end',p[-1],Y[-1],'lot ground',[R1(G(LOT[0]+a,LOT[1]+b)) for a in(-62,0,62) for b in(-28,28)],'lane',R1(Y[i1]))
pickle.dump(dict(T=T,HP=HP,lot=lot,mouth=mouth,st=st,parts=parts,PO=PO,falls=falls,glade=glade,trs=trs,D19=D19,OLD=OLD,mats=mats,allr=allr),open('exp2.pkl','wb'))

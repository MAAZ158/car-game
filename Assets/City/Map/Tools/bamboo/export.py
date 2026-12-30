# Bamboo lanes -> Data/bamboo_1.json (surface), bamboo_2.json (rails, ground) and bamboo_3.json (plants, places) for BuildBamboo.luau. Uses plan.py (lanes, heights) and geo.py (surface)
import sys;sys.path.insert(0,'/home/claude/kita')
from kbase import *
import pickle
from shapely.geometry import Point
from scipy.spatial import cKDTree
rng=random.Random(21);R1=lambda v:round(float(v),1);out,N,J,nid=pickle.load(open('plan.pkl','rb'));g=pickle.load(open('geo.pkl','rb'));vx,vy,tr,seam,gs,PADS,E=[g[k] for k in('vx','vy','tr','seam','gs','PADS','E')]
A=unary_union(gs);S=g['SURF'];G=lambda x,z:float(gy(x,z));RD={r['id']:r for r in R}
def Y(x,z):
    u,v=(x-g['gx0'])/4,(z-g['gz0'])/4;i,j=int(u),int(v);c=S[j:j+2,i:i+2];p,q=u-i,v-j;w=np.array([[(1-p)*(1-q),p*(1-q)],[(1-p)*q,p*q]]);m=~np.isnan(c);return float((c[m]*w[m]).sum()/w[m].sum()) if w[m].sum()>1e-6 else float('nan')
BX=(-960,-2690,1372,-1650)
# pillars of the expressway, by the rule of BuildRoads
sp=np.array([[p[0],p[1],p[-1]] for p in RD['spur']['points']]);SP=LineString(sp[:,[0,2]]);PIL=[];d=75
for i in range(1,len(sp)):
    d+=np.linalg.norm(sp[i]-sp[i-1])
    if d>=150:
        d=0
        for k in(0,1,-1,2,-2,3,-3,4,-4):
            if 0<=i+k<len(sp):
                q=sp[i+k]
                if all(LineString([(a[0],a[-1]) for a in r['points']]).distance(Point(q[0],q[2]))>r['width']/2+7 for r in R if r.get('mode')=='ground' and len(r['points'])>1): PIL.append((q[0],q[2]));break
PIL=[p for p in PIL if BX[1]<p[1]<BX[3]];print('pillars',[(round(x),round(z),'to lanes %.0f'%A.distance(Point(x,z))) for x,z in PIL])
# places: terrace { x, z, half width, half depth, height }
SHR=(-20,-2592,58,40);TEA=(-425,-2250,50,30);WEL=(1005,-1848,24,22)
ter=[[*t,R1(np.mean([G(t[0]+a*t[2]*.7,t[1]+b*t[3]*.7) for a in(-1,0,1) for b in(-1,0,1)]))] for t in(SHR,TEA,WEL)];TP=[box(t[0]-t[2],t[1]-t[3],t[0]+t[2],t[1]+t[3]) for t in ter]
ter[1][4]=150.9 # so that the pond's level, 0.9 lower, lies in the middle of a cell of 4
POND=[-391,-2246,11,9,150.0]
D3=box(-365,-2120,-225,-1975)
# ways on foot
ST={'gates':[(-20,-2440),(-34,-2490),(-20,-2530),(-20,-2553)],'tea_up':[(-440,-2380),(-450,-2330),(-446,-2281)],'tea_down':[(-425,-2219),(-440,-2170),(-430,-2100)],'low_1':[(-310,-1915),(-296,-1850),(-310,-1775)],'low_2':[(420,-1965),(398,-1880),(420,-1785)],'well_up':[(1030,-1925),(1012,-1890),(1005,-1871)],'well_down':[(1005,-1825),(985,-1800),(975,-1760)],'meet':[(545,-2190),(548,-2150),(545,-2095)]}
AE=unary_union([A.buffer(1.2),E.buffer(1.2)]);stairs=[];openings=[];SL=[]
for n,L in ST.items():
    l=LineString(spl(L,60)) if len(L)>2 else LineString(L);q=l.difference(unary_union([AE,*[t.buffer(-.5) for t in TP]]));q=max(getattr(q,'geoms',[q]),key=lambda a:a.length)
    # only the piece between road and place; its ends give the openings
    k=max(2,round(q.length/6));P=[q.interpolate(t).coords[0] for t in np.linspace(0,q.length,k)];SL.append(q)
    H_=[]
    for e in(P[0],P[-1]):
        pe=Point(e);y=None
        if A.distance(pe)<3: y=Y(*A.exterior.interpolate(A.exterior.project(pe)).coords[0]) if hasattr(A,'exterior') else Y(*min((a.exterior.interpolate(a.exterior.project(pe)) for a in gs),key=lambda c:c.distance(pe)).coords[0]);openings.append([R1(e[0]),R1(e[1]),R1(y),0])
        elif E.distance(pe)<3:
            r=min((RD[i] for i in('bamboo_lane','kn_1','market_st')),key=lambda r:LineString([(a[0],a[-1]) for a in r['points']]).distance(pe));y=float(min(r['points'],key=lambda a:math.hypot(a[0]-e[0],a[-1]-e[1]))[1]);openings.append([R1(e[0]),R1(e[1]),R1(y),1])
        else: y=min(((t.distance(pe),u[4]) for t,u in zip(TP,ter)))[1]
        H_.append(R1(y))
    gr=abs(H_[0]-H_[1])/q.length;print(n,'length %.0f from %.0f to %.0f slope %.0f %%'%(q.length,*H_,gr*100));stairs.append(dict(name=n,p=[[R1(a),R1(b)] for a,b in P],y=H_))
SU=unary_union(SL)
# rails: the outline without the mouths, with the height of the ground behind it: walls of stone where the lane is cut in deep
rails=[];cut=0;edge=[]
for a in gs:
    for r in[a.exterior,*a.interiors]:
        idx={(round(x,2),round(z,2)) for x,z in r.coords};l=LineString(r.coords);n=max(8,round(l.length/10));ccw=r.is_ccw
        P=np.array([l.interpolate(l.length*k/n).coords[0] for k in range(n)]);t=np.roll(P,-1,0)-np.roll(P,1,0);t/=np.hypot(*t.T)[:,None];o=np.c_[t[:,1],-t[:,0]]
        o=np.array([v if not A.contains(Point(p+v*2)) else -v for p,v in zip(P,o)]);y=np.array([Y(*p) for p in P]);dif=np.array([G(*(p+v*16)) for p,v in zip(P,o)])-y;dif=np.convolve(np.r_[dif[-3:],dif,dif[:3]],np.ones(7)/7,'valid');h=np.where(dif>6,np.clip((dif-2)*.6,3,9),0)
        run=[]
        for k in range(n+1):
            p=P[k%n]
            if E.distance(Point(p))<2.2: 
                if len(run)>2: rails.append(run)
                run=[]
            else: run.append([R1(p[0]),R1(p[1]),round(float(y[k%n]),2),R1(h[k%n])]);edge.append((*p,y[k%n],h[k%n]))
        if len(run)>2: rails.append(run)
walls=sum(q[3]>0 for r in rails for q in r);print('rail runs',len(rails),'points',sum(map(len,rails)),'with stone wall',walls)
# ground field on a grid of 8: distance to the surface, its height, the wall behind the edge
ed=np.array(edge);tree=cKDTree(ed[:,:2]);NX,NZ=(BX[2]-BX[0])//8+1,(BX[3]-BX[1])//8+1;CH='0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz-_';fd=[];fy=[];fw=[]
prA=prep(A)
for j in range(NZ):
    a=b=c=''
    for i in range(NX):
        x,z=BX[0]+i*8,BX[1]+j*8;p=Point(x,z);di,ii=tree.query((x,z),k=40);ins=prA.contains(p);d=0 if ins else A.distance(p);w=1/np.maximum(di,.7)**3;y=float((w*ed[ii,2]).sum()/w.sum()) if not ins else Y(x,z);hw=float((w*ed[ii,3]).sum()/w.sum())
        if y!=y: y=float((w*ed[ii,2]).sum()/w.sum())
        a+=CH[int(min(63,round(d)))];v=int(np.clip(round((y-50)/.06),0,4095));b+=CH[v//64]+CH[v%64];c+=CH[int(round(hw*5))]
    fd.append(a);fy.append(b);fw.append(c)
# mouths: groups of seam points
sx=vx[seam];lab=[];mouths=[]
for p in sx:
    for m in mouths:
        if min(math.hypot(*(p-q)) for q in m)<32: m.append(p);break
    else: mouths.append([p])
print('mouths',len(mouths),[(round(np.mean([q[0] for q in m])),round(np.mean([q[1] for q in m])),len(m)) for m in mouths])
# middle lines for the mini map
mini=[[[R1(q[0]),R1(q[1]),R1(q[2])] for q in L[::4]]+[[R1(v) for v in L[-1]]] for i,w,L in out];wid=[w for i,w,L in out]
D1=dict(box=list(BX),vert=[[round(float(a),2),round(float(b),2),round(float(y),2),int(s)] for (a,b),y,s in zip(vx,vy,seam)],tri=[[int(v)+1 for v in t] for t in tr],mini=mini,wid=wid,openings=openings,terraces=ter,walls=fw,pond=POND)
s=json.dumps(D1,separators=(',',':'));open(D+'bamboo_1.json','w').write(s);print('chars 1',len(s))
s=json.dumps(dict(rails=rails,field=dict(cell=8,d=fd,y=fy)),separators=(',',':'));open(D+'bamboo_2.json','w').write(s);print('chars 2',len(s))
# ---- plants { x, z, kind 3..6, size, looks towards (deg), pair, first row, dry }
sm=lambda s_,k:(lambda q:(q-q.min())/(q.max()-q.min()))(gaussian_filter(np.random.RandomState(k).randn(700,320),s_));den=sm(9,5);dry=sm(12,8);FF=lambda M,x,z:float(M[min(699,max(0,int((x+980)/4))),min(319,max(0,int((z+2700)/4)))])
no=unary_union([A.buffer(6),E.buffer(8),SU.buffer(6),D3,*[t.buffer(4) for t in TP],*[Point(p).buffer(9) for p in PIL]]);pn=prep(no);T=[];cell={}
def ok(x,z,r):
    k=(int(x//24),int(z//24));return all(math.hypot(x-t[0],z-t[1])>r for a in(-1,0,1) for b in(-1,0,1) for t in cell.get((k[0]+a,k[1]+b),[]))
SPY=lambda x,z:float(np.interp(SP.project(Point(x,z)),np.r_[0,np.cumsum(np.hypot(np.diff(sp[:,0]),np.diff(sp[:,2])))],sp[:,1]))
def add(x,z,k,s_,yaw,near,first):
    if SP.distance(Point(x,z))<35+34:                                          # under the expressway: only what stays below its deck
        room=SPY(x,z)-4-G(x,z)-5
        if room<26: return
        k,s_=3,min(1.05,room/45)
    t=[R1(x),R1(z),k,round(s_,2),int(yaw)%360,int(near),int(first),int(k==3 and FF(dry,x,z)>.72 and rng.random()<.5)];T.append(t);cell.setdefault((int(x//24),int(z//24)),[]).append(t)
AB=box(BX[0]+50,BX[1]+40,BX[2]-22,BX[3]);pa=prep(AB)
def rowalong(P,step,off,sc,keep=lambda x,z:True):
    B=P.buffer(off);n=0
    for q in getattr(B,'geoms',[B]):
        for r in[q.exterior,*q.interiors]:
            t=rng.uniform(0,step)
            while t<r.length:
                a=r.interpolate(t);x,z=a.x+rng.uniform(-1.2,1.2),a.y+rng.uniform(-1.2,1.2);t+=step*rng.uniform(.86,1.14)
                if pn.contains(Point(x,z)) or not pa.contains(Point(x,z)) or not keep(x,z) or not ok(x,z,step*.72): continue
                c=P.boundary.interpolate(P.boundary.project(Point(x,z)));yaw=math.degrees(math.atan2(-(c.x-x),-(c.y-z)));add(x,z,rng.choice((4,5,4,5,6)),rng.uniform(*sc),yaw+rng.uniform(-14,14),1,1);n+=1
    return n
BL=LineString([(a[0],a[-1]) for a in RD['bamboo_lane']['points']]).buffer(32,cap_style=2);KN=LineString([(a[0],a[-1]) for a in RD['kn_1']['points']]).buffer(24,cap_style=2);MK=LineString([(a[0],a[-1]) for a in RD['market_st']['points']]).buffer(32,cap_style=2)
print('rows',rowalong(BL,24,14,(.95,1.1)),rowalong(A,17.5,10.5,(.62,.78)),rowalong(KN,22,12,(.8,.95),lambda x,z:z<-1650),rowalong(MK,24,14,(.85,1.0),lambda x,z:x>-990))
for r0,tries in((19,26000),(16,22000)):
    for _ in range(tries):
        x,z=rng.uniform(*BX[::2]),rng.uniform(BX[1],BX[3]);p=Point(x,z)
        if pn.contains(p) or A.distance(p)<15 or not pa.contains(p) or rng.random()>.25+1.2*FF(den,x,z) or not ok(x,z,r0): continue
        dl=min(A.distance(p),E.distance(p));add(x,z,3 if rng.random()<.72 else 6,(rng.uniform(.8,1.2) if T is None else rng.uniform(.82,1.25)) if rng.random()<.9 else .62,rng.randrange(360),0,dl<46)
for t in T:
    if t[2]==6 and not t[5]: t[3]=round(t[3]*.62,2)
FU={3:1716,4:2354,5:2354,6:2112};LO={3:416,4:462,5:462,6:504};A_=np.array([[t[0],t[1],700 if t[6] else 380,FU[t[2]] if t[5] else 0,LO[t[2]],170] for t in T]);wr=[]
for x in range(-900,1300,110):
    for z in range(-2600,-1700,110): dd=np.hypot(A_[:,0]-x,A_[:,1]-z);q=(dd<A_[:,5])&(A_[:,3]>0);wr.append(int((np.where(q,A_[:,3],A_[:,4])*(dd<A_[:,2])).sum()))
print('clumps',len(T),np.bincount([t[2] for t in T]),'pairs',sum(t[5] for t in T),'dry',sum(t[7] for t in T),'triangles worst',max(wr),'mean',int(np.mean(wr)))
# lanterns beside the lanes; rocks, moss; bays, stalls
lamp=[];last=[]
for i,w,q in out:
    l=LineString(q[:,[0,2]])
    for nn,t in enumerate(np.arange(25,l.length-15,68)):
        sg=1 if nn%2 else -1
        for dt in(0,8,-8,16,-16,24):
            a,b=np.array(l.interpolate(t+dt-3).coords[0]),np.array(l.interpolate(t+dt+3).coords[0]);u=(b-a)/max(1e-6,np.hypot(*(b-a)));o=np.array([-u[1],u[0]])*sg;p=(a+b)/2+o*(w/2+3.6);P_=Point(p);d_=A.distance(P_)
            if 2.6<d_<4.6 and E.distance(P_)>6 and SU.distance(P_)>6 and all(math.hypot(*(p-m))>40 for m in last): last.append(p);lamp.append([R1(p[0]),R1(p[1]),round(math.degrees(math.atan2(o[0],o[1])))%360,int(len(lamp)%3!=2)]);break
rock=[]
for _ in range(3000):
    x,z=rng.uniform(*BX[::2]),rng.uniform(BX[1],BX[3]);p=Point(x,z);da=A.distance(p)
    if len(rock)<170 and pa.contains(p) and da>5.5 and E.distance(p)>9 and SU.distance(p)>5 and not D3.contains(p) and all(t.distance(p)>2 for t in TP) and rng.random()<(.9 if da<30 else .15): rock.append([R1(x),R1(z),rng.choice((1,2,3)),round(rng.uniform(.25,.85),2),rng.randrange(360)])
fall=[]
for t in T:
    if t[5] and all(math.hypot(t[0]-f[0],t[1]-f[1])>120 for f in fall): fall.append([t[0],t[1]])
D2=dict(plants=T,lamp=lamp,rock=rock,fall=fall,stairs=stairs,meet=[545,-2208,46,24,R1(PADS[0][1])],stall=[-430,-1722,52,20,R1(PADS[1][1])])
s=json.dumps(D2,separators=(',',':'));open(D+'bamboo_3.json','w').write(s);print('chars 3',len(s),'lamps',len(lamp),'rocks',len(rock),'terraces',ter,'openings',len(openings))
pickle.dump(dict(T=T,A=A,E=E,TP=TP,SL=SL,lamp=lamp,rock=rock,rails=rails,ter=ter,PIL=PIL),open('exp.pkl','wb'))

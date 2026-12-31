# Mountains, west part -> Data/mountain_m1.json (road surface, rails), _w2.json (ground), _w3.json (trees, places) for BuildMountain.luau. After route.py, plan.py, geo.py
import sys;sys.path.insert(0,'/home/claude/kita');sys.argv=['x']
from kbase import *
import pickle
from shapely.geometry import Point,Polygon
from shapely import contains_xy,distance as sd,points as sp_
from scipy.spatial import cKDTree
rng=random.Random(5);R1=lambda v:round(float(v),1);out,N,J,nid=pickle.load(open('plan_m.pkl','rb'));g=pickle.load(open('geo_m.pkl','rb'));vx,vy,tr,seam,gs,PADS,E=[g[k] for k in('vx','vy','tr','seam','gs','PADS','E')]
A=unary_union(gs);S=g['SURF'];G=lambda x,z:float(gy(x,z));RD={r['id']:r for r in R}
def Y(x,z):
    u,v=(x-g['gx0'])/4,(z-g['gz0'])/4;i,j=int(u),int(v);c=S[j:j+2,i:i+2];p,q=u-i,v-j;w=np.array([[(1-p)*(1-q),p*(1-q)],[(1-p)*q,p*q]]);m=~np.isnan(c);return float((c[m]*w[m]).sum()/w[m].sum()) if w[m].sum()>1e-6 else float('nan')
BX=(-1520,-4748,1560,-2690);FB=[(-1520,-3560,-184,-2936),(-1064,-3180,704,-2692),(-184,-3620,400,-3332),(824,-4004,1544,-3324)];MORE=[(-1860,-3570,-1530,-3320),(-1780,-2965,-1400,-2700)]
ALL=unary_union([LineString([(p[0],p[-1]) for p in r['points']]).buffer(r['width']/2) for r in R if len(r['points'])>1 ])
# terraces { x, z, half width, half depth, height }: shrine above its long stair of gates; platform at the falls
JET=(-915,-3503,24,11,367.8);TOW=(542,-4180,17,17,559.5);ter=[list(JET),list(TOW)];TP=[box(t[0]-t[2],t[1]-t[3],t[0]+t[2],t[1]+t[3]) for t in ter]
near=lambda i,x,z:min(RD[i]['points'],key=lambda p:math.hypot(p[0]-x,p[-1]-z))
AE=unary_union([A.buffer(1.2),ALL.buffer(1.2)]);stairs=[];openings=[];SL=[]
ST={'dam':[(-748,-3447),(-776,-3460),(-830,-3470),(-885,-3481),(-905,-3495)],'tower':[(500,-3994),(492,-4040),(512,-4100),(540,-4164)]}
for n,L in ST.items():
    l=LineString(spl(L,60));q=l.difference(unary_union([AE,*[t.buffer(-.5) for t in TP]]));q=max(getattr(q,'geoms',[q]),key=lambda a:a.length);k=max(3,round(q.length/6));P=[q.interpolate(t).coords[0] for t in np.linspace(0,q.length,k)];SL.append(q);H_=[]
    for e in(P[0],P[-1]):
        pe=Point(e)
        if A.distance(pe)<3: c=min((a.exterior.interpolate(a.exterior.project(pe)) for a in gs),key=lambda c:c.distance(pe));y=Y(c.x,c.y);openings.append([R1(e[0]),R1(e[1]),R1(y),0])
        elif ALL.distance(pe)<3: r=min((RD[i] for i in('skyline_mid','kagero_pass')),key=lambda r:LineString([(a[0],a[-1]) for a in r['points']]).distance(pe));y=float(min(r['points'],key=lambda a:math.hypot(a[0]-e[0],a[-1]-e[1]))[1]);openings.append([R1(e[0]),R1(e[1]),R1(y),1])
        else: y=min(((t.distance(pe),u[4]) for t,u in zip(TP,ter)))[1]
        H_.append(R1(y))
    print(n,'length %.0f from %.0f to %.0f slope %.0f %%'%(q.length,*H_,abs(H_[0]-H_[1])/q.length*100));stairs.append(dict(name=n,p=[[R1(a),R1(b)] for a,b in P],y=H_))
SU=unary_union(SL);rails=[];edge=[]
for a in gs:
    for r in[a.exterior,*a.interiors]:
        l=LineString(r.coords);n=max(8,round(l.length/10));P=np.array([l.interpolate(l.length*k/n).coords[0] for k in range(n)]);t=np.roll(P,-1,0)-np.roll(P,1,0);t/=np.hypot(*t.T)[:,None];o=np.c_[t[:,1],-t[:,0]]
        o=np.array([v if not A.contains(Point(p+v*2)) else -v for p,v in zip(P,o)]);y=np.array([Y(*p) for p in P]);dif=np.array([G(*(p+v*16)) for p,v in zip(P,o)])-y;dif=np.convolve(np.r_[dif[-3:],dif,dif[:3]],np.ones(7)/7,'valid');h=np.where(dif>7,np.clip((dif-2)*.6,3,10),0);h=np.array([0 if any(math.hypot(p[0]-o_[0],p[1]-o_[1])<20 for o_ in openings) else q for p,q in zip(P,h)]);run=[]
        for k in range(n+1):
            p=P[k%n]
            if E.distance(Point(p))<2.2:
                if len(run)>2: rails.append(run)
                run=[]
            else: run.append([R1(p[0]),R1(p[1]),round(float(y[k%n]),2),R1(h[k%n])]);edge.append((*p,y[k%n],h[k%n]))
        if len(run)>2: rails.append(run)
print('rail points',sum(map(len,rails)),'stone wall',sum(q[3]>0 for r in rails for q in r))
ed=np.array(edge);tree=cKDTree(ed[:,:2]);CH='0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz-_';prA=prep(A);F=[]
for b in FB:
    NX,NZ=(b[2]-b[0])//8+1,(b[3]-b[1])//8+1;fd=[];fy=[];fw=[];lo=min(q[2] for q in edge if b[0]<=q[0]<=b[2] and b[1]<=q[1]<=b[3])-6
    for j in range(NZ):
        a=bb=c=''
        for i in range(NX):
            x,z=b[0]+i*8,b[1]+j*8;p=Point(x,z);di,ii=tree.query((x,z),k=40);ins=prA.contains(p);d=0 if ins else A.distance(p);w=1/np.maximum(di,.7)**3;y=Y(x,z) if ins else float('nan')
            if y!=y: y=float((w*ed[ii,2]).sum()/w.sum())
            a+=CH[int(min(63,round(d)))];v=int(np.clip(round((y-lo)/.06),0,4095));bb+=CH[v//64]+CH[v%64];c+=CH[int(round(float((w*ed[ii,3]).sum()/w.sum())*5))]
        fd.append(a);fy.append(bb);fw.append(c)
    F.append(dict(box=list(b),cell=8,base=R1(lo),d=fd,y=fy,w=fw))
mini=[[[R1(q[0]),R1(q[1]),R1(q[2])] for q in L[::4]]+[[R1(v) for v in L[-1]]] for i,w,L in out];wid=[w for i,w,L in out]
def dump(n,o): s=json.dumps(o,separators=(',',':'));open(D+n,'w').write(s);print(n,len(s))
for v in ter:
    cx=[G(v[0]+a*v[2],v[1]+b*v[3]) for a in(-1,0,1) for b in(-1,0,1)];print('terrace',v,'ground',R1(min(cx)),R1(max(cx)))
dump('mountain_m1.json',dict(box=list(BX),vert=[[round(float(a),2),round(float(b),2),round(float(y),2),int(s)] for (a,b),y,s in zip(vx,vy,seam)],tri=[[int(v)+1 for v in t] for t in tr],mini=mini,wid=wid,openings=openings,terraces=ter,rails=rails))
dump('mountain_m2.json',dict(fields=F))
# ---- the forest. Old trees first, younger ones into the gaps; the kind follows the height, the steepness and slow noise. { x, z, kind, size, turn, first row }
H=np.load('h10.npy');HS=gaussian_filter(H,1.5);gz,gx=np.gradient(HS,10);SLP=np.hypot(gx,gz);ij=lambda x,z:(min(H.shape[0]-1,int((z+4750)/10)),min(H.shape[1]-1,int((x+4750)/10)))
sm=lambda s_,k:(lambda q:(q-q.mean())/q.std())(gaussian_filter(np.random.RandomState(k).randn(230,960),s_));n1,n2,n3=sm(14,1),sm(5,2),sm(24,3)
lake=affinity.scale(Point(-950,-3879).buffer(1),506,379);st=json.load(open(D+'markers.json'))['waterfall'];brook=LineString([(p[0],p[2]) for p in st['stream']]+[(-4227,-3586),(-4180,-3480),(-4130,-3400),(-4090,-3300)]).buffer(17).union(Point(-4227,-3586).buffer(52))
sak=box(-4500,-3000,-2000,-2400);RO=ALL;pl=unary_union([t.buffer(6) for t in TP]);hard=unary_union([lake,sak,SU.buffer(7),pl,Point(542,-4180).buffer(46),box(-990,-3560,-840,-3470)]);ph=prep(hard)
RAD={1:19,2:15,3:16,4:13,5:15,6:14};TR={1:2.2,2:1.8,3:1.6,4:1.5,5:1.5,6:1.5};T=[];cell={}
look=Polygon([(182,-3092),(274,-3092),(360,-2960),(110,-2960)])                              # free view from the lookout
def ok(x,z,r):
    k=(int(x//40),int(z//40));return all(math.hypot(x-t[0],z-t[1])>(r+t[6])*.5 for a in(-1,0,1) for b in(-1,0,1) for t in cell.get((k[0]+a,k[1]+b),[]))
def kind(x,z,y,s_):
    a,b,c=[n[ij(x,z)] for n in(n1,n2,n3)]
    if y<185+28*a and rng.random()<(.62 if c>-.2 else .25): return 6 if b>.75 and rng.random()<.5 else 5
    if y>430+35*a: return rng.choice((3,4,4,3,2))
    if rng.random()<.035 and y<380: return 6
    if s_>.52: return rng.choice((3,4,2))
    return rng.choice((1,2,2,1,2,4) if c>-.6 else (3,4,2,4))
def add(x,z,k,s,first,space): t=[R1(x),R1(z),int(k),round(float(s),2),rng.randrange(360),first,space];T.append(t);cell.setdefault((int(x//40),int(z//40)),[]).append(t)
def fits(x,z,k,s,dl,dr):
    """no trunk near a lane; branches lower than 14 stay off lanes and roads"""
    low={1:10.8,2:10.8,3:24,4:31,5:10.5,6:7.4}[k]*s
    if dl<TR[k]*s+7 or dr<TR[k]*s+11: return False
    return low>=14.6 or min(dl,dr)>RAD[k]*s+1.5
OLD=json.load(open(D+'mountain_w3.json'))['trees']
for t in OLD:
    if t[0]>-1960: cell.setdefault((int(t[0]//40),int(t[1]//40)),[]).append([*t,25])
pts=[]
for P_,step,off in((A,21,11.5),(RO.intersection(box(-1400,*BX[1:])),30,17)):
    B=P_.buffer(off)
    for q in getattr(B,'geoms',[B]):
        for r in[q.exterior,*q.interiors]:
            t=rng.uniform(0,step)
            while t<r.length: a=r.interpolate(t);pts.append((a.x+rng.uniform(-3,3),a.y+rng.uniform(-3,3),1));t+=step*rng.uniform(.7,1.4)
for n_,sp in((9000,36),(16000,30),(26000,25)): pts+=[(rng.uniform(BX[0]+14,BX[2]),rng.uniform(BX[1]+14,BX[3]),sp) for _ in range(n_)]
for b in MORE: pts+=[(rng.uniform(b[0],b[2]),rng.uniform(b[1],b[3]),30) for _ in range(1500)]
TR_=unary_union([box(-1400,*BX[1:]),*[box(*b) for b in MORE]]);prT=prep(TR_)
PA=np.array(pts);dL=sd(sp_(PA[:,0],PA[:,1]),A);dR=sd(sp_(PA[:,0],PA[:,1]),RO)
for (x,z,sp),dl,dr in zip(pts,dL,dR):
    if not(prT.contains(Point(x,z)) and z>BX[1]+10) or dl<8 or dr<12 or ph.contains(Point(x,z)): continue
    j,i=ij(x,z);y=H[j,i];s_=SLP[j,i];d=min(dl,dr)
    bare=x<-1520 and z<-3300
    if s_>(1.3 if bare else .95) or (s_>.72 and not bare and rng.random()<.6) or y+30*n2[j,i]>690: continue
    first=int(d<34);far=d>260
    if sp>1 and not bare and (rng.random()>.93-.16*n2[j,i]*-1-.0004*max(0,y-430)): continue
    if not bare and (sp==36 and not far or sp==25 and far): continue
    k=kind(x,z,y,s_);big=rng.uniform(.85,1.35) if k<5 else rng.uniform(.8,1.2)
    if first and k in(1,2): big=rng.uniform(1.36,1.62)
    if far: big*=1.18
    if look.contains(Point(x,z)):
        if y+[0,54,61,56,65,40,25][k]*big>312: big=max(.6,(308-y)/[0,54,61,56,65,40,25][k])
        if big<.62 or y+[0,54,61,56,65,40,25][k]*big>312: continue
    space=(20 if first else 23 if d<130 else 25 if not far else 34)*(.8+.2*big)
    if ok(x,z,space) and fits(x,z,k,big,dl,dr): add(x,z,k,big,first,space)
T=[t[:6] for t in T];TT=np.array(T);FU={1:5602,2:5844,3:5196,4:5068,5:5672,6:5556};LO={1:1428,2:1486,3:1504,4:1510,5:1224,6:1236};wr=[]
for i,w,q in out:
    for p in q[::12]: d=np.hypot(TT[:,0]-p[0],TT[:,1]-p[2]);f=TT[:,5]>0;wr.append(int(sum(np.where(d>230,6,np.where((d<95)&f,[FU[int(k)] for k in TT[:,2]],[LO[int(k)] for k in TT[:,2]])))))
print('trees',len(T),np.bincount(TT[:,2].astype(int)),'first rows',int(TT[:,5].sum()),'triangles worst',max(wr),'mean',int(np.mean(wr)))
# lanterns, boulders, trunks on the ground, bushes, falling needles
lamp=[];last=[]
for i,w,q in out:
    l=LineString(q[:,[0,2]])
    for nn,t in enumerate(np.arange(30,l.length-15,92)):
        sg=1 if nn%2 else -1
        for dt in(0,8,-8,16,-16,24):
            a,b=np.array(l.interpolate(t+dt-3).coords[0]),np.array(l.interpolate(t+dt+3).coords[0]);u=(b-a)/max(1e-6,np.hypot(*(b-a)));o=np.array([-u[1],u[0]])*sg;p=(a+b)/2+o*(w/2+3.6);P_=Point(p);d_=A.distance(P_)
            if 2.6<d_<4.6 and E.distance(P_)>6 and SU.distance(P_)>6 and all(math.hypot(*(p-m))>55 for m in last): last.append(p);lamp.append([R1(p[0]),R1(p[1]),round(math.degrees(math.atan2(o[0],o[1])))%360,int(len(lamp)%2==0)]);break
TK=cKDTree(TT[:,:2]);rock=[];log=[];bush=[];fall=[]
for _ in range(30000):
    x,z=rng.uniform(BX[0]+20,BX[2]-5),rng.uniform(BX[1]+20,BX[3]);p=Point(x,z);da,dr=A.distance(p),RO.distance(p);d=min(da,dr)
    if da<6 or dr<12 or d>150 or ph.contains(p): continue
    j,i=ij(x,z);dt=TK.query((x,z))[0]
    if len(rock)<330 and SLP[j,i]>.22+.3*rng.random() and dt>6: rock.append([R1(x),R1(z),rng.choice((1,1,2,3)),round(min(rng.uniform(.5,1.1)+(rng.random()<.2)*1.0,.09*d+.2),2),rng.randrange(360)])
    elif len(log)<60 and 12<d<70 and SLP[j,i]<.4 and dt>9 and all(math.hypot(x-q[0],z-q[1])>70 for q in log): log.append([R1(x),R1(z),rng.randrange(360),R1(rng.uniform(14,26)),round(rng.uniform(1.3,2.4),2)])
    elif len(bush)<700 and d<60 and n2[j,i]>-.2 and dt>5: bush.append([R1(x),R1(z),rng.randrange(360),round(rng.uniform(.5,1.1),2),rng.choice((1,2,2))])
for t in T:
    if t[5] and all(math.hypot(t[0]-f[0],t[1]-f[1])>150 for f in fall): fall.append([t[0],t[1]])
PD=[[R1(v) for v in g_.bounds]+[R1(y)] for g_,y in PADS]
dump('mountain_m3.json',dict(trees=T,lamp=lamp,rock=rock,log=log,bush=bush,fall=fall,stairs=stairs,cabins=PD[0],paddock=PD[1],rest=PD[2]))
print('lamps',len(lamp),'rocks',len(rock),'logs',len(log),'bushes',len(bush),'fall',len(fall),'openings',openings);pickle.dump(dict(T=T,A=A,ALL=ALL),open('exp_m.pkl','wb'))
W_=1700;h_=cv2.resize(H[:215,285:635],(1750,1075));W_=1750;im=np.zeros((1075,W_,3),np.uint8);a,b=np.gradient(gaussian_filter(h_,2),2);im[:]=((np.dstack([np.full_like(h_,60),np.full_like(h_,88),np.full_like(h_,70)]))*(1/np.sqrt(1+a*a+b*b)*(.75+.7*a+.7*b)).clip(.3,1.3)[...,None]).clip(0,255);Q=lambda x,z:(int((x+1900)/2),int((z+4750)/2))
cv2.fillPoly(im,[np.array([Q(*p) for p in affinity.scale(Point(-950,-3879).buffer(1),491,364).exterior.coords])],(150,120,60))
for r in R: cv2.polylines(im,[np.array([Q(p[0],p[-1]) for p in r['points']])],False,(190,190,190),max(1,int(r['width']/2)))
for a in gs: cv2.fillPoly(im,[np.array([Q(*p) for p in a.exterior.coords])]+[np.array([Q(*p) for p in q.coords]) for q in a.interiors],(120,175,215))
for t in sorted(T,key=lambda t:t[1]): r=max(3,int(RAD[t[2]]*t[3]/2*.8));cv2.circle(im,Q(t[0]+3,t[1]+4),r,(20,30,22),-1);cv2.circle(im,Q(t[0],t[1]),r,{1:(48,82,40),2:(56,92,46),3:(72,120,70),4:(64,108,62),5:(70,150,118),6:(50,70,200)}[t[2]],-1)
for t in TP: cv2.rectangle(im,Q(*t.bounds[:2]),Q(*t.bounds[2:]),(170,190,215),-1)
for q in SL: cv2.polylines(im,[np.array([Q(*p) for p in q.coords])],False,(50,60,220),4)
cv2.imwrite('middle.jpg',im)

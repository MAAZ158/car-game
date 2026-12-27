# Kita, step 1: hill, streets, stairs, tunnel on one height surface; writes Data/kita_ground.json and Data/kita_heights.txt
from lanes import *
import pickle,os
from shapely.ops import substring
random.seed(4);PL=pickle.load(open('plan.pkl','rb'));B64='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/'
LN={n:(w,LineString(p),k) for n,w,p,k in L}
def ext(n,a=None,b=None):
    w,l,k=LN[n];c=list(l.coords);c=([a] if a else [])+c+([b] if b else []);LN[n]=(w,LineString(c),k)
ext('stairs_grand',b=(-1334,-307));ext('stairs_south',b=(-1314,-263));ext('stairs_east',a=(-960,-329),b=(-1226,-321))
PYARD=TOPP;PY=TOP-1
# tunnel: under the hill, a shallow dip so that the roof stays covered
TUN=LineString(list(TUN.coords)+[(-1030,-446.5),(-1000,-447),(-970,-447)]);tl=TUN.difference(EX.buffer(1.5));tl=max(tl.geoms,key=lambda q:q.length) if tl.geom_type!='LineString' else tl
if tl.coords[0][0]>tl.coords[-1][0]: tl=LineString(list(tl.coords)[::-1])
TW,TE=-1396,-1212;x0_,x1_=tl.coords[0][0],tl.coords[-1][0];y0_,y1_=H(x0_,-436),H(x1_,-446);FL=31.0
def tf(x):
    y=np.interp(x,[x0_,x0_+8,TW-6,TE+10,x1_],[y0_,y0_-.3,FL,FL,y1_]);return float(y)
print('tunnel ends',round(x0_),round(x1_),'floor',round(y0_,1),FL,round(y1_,1),'grade in',round((y0_-FL)/(TW-x0_-14)*100,1))
# level places
HO={k:(q,h) for q,k,h in PL['HO'] if k in('inn','salon','arcade','temple','bath','music','tea')}
sy=lambda n,x,z:H(*[c for c in LN[n][1].interpolate(LN[n][1].project(Point(x,z))).coords[0]])
pads=[('plaza',TOPP,PY),('inn',box(-1407,-374,-1341,-313),sy('stairs_grand',-1374,-303)),('salon',box(-1419,-262,-1372,-200),sy('stairs_salon',-1426,-232)),('temple',box(-1640,-594,-1552,-541),None),('arcade',box(-1597,-733,-1537,-666),H(-1532,-700)),('bath',box(-1468,-982,-1394,-908),None),('music',box(-1210,-964,-1105,-868),55.5),('tea',box(-1826,-948,-1774,-906),None),('play',box(-1370,-740,-1318,-690),None)]
O=off.copy();fx=fix.copy();LV={}
def pad(k,g,y):
    m=mask(g);b=g.centroid
    if y is None: y=float(kbase.HH[m].mean())
    LV[k]=y;f=m&~fix if k!='plaza' else m;O[f]=(y-HH0)[f];fx[f]=True
HH0=HF-0 # surface so far
O=np.zeros_like(HF);fx=fix.copy()
for k,g,y in pads: pad(k,g,y)
ponds=[]
for i,q in enumerate(PL['pond']):
    q=q.difference(CAR.buffer(7));q=max(q.geoms,key=lambda t:t.area) if q.geom_type!='Polygon' else q;m=mask(q.buffer(7))&~fx;y=float(kbase.HH[m].mean());O[m]=(y-HH0)[m];fx[m]=True;ponds.append([q,y])
dm=mask(box(-1772,-797,-1643,-666))&~fix;O[dm]=(T-HH0)[dm];fx|=dm
base_=O.copy();lam=(C/26)**2
for _ in range(900):
    Q=np.pad(O,1,mode='edge');O=np.where(fx,base_,(Q[:-2,1:-1]+Q[2:,1:-1]+Q[1:-1,:-2]+Q[1:-1,2:])/(4+lam))
kbase.HH=HH0+O;print({k:round(v,1) for k,v in LV.items()},'pads moved ground by',round(O.min(),1),round(O.max(),1))
cov=[min(H(x,tl.interpolate(tl.project(Point(x,-440))).y+o) for o in(-18,0,18))-tf(x) for x in range(TW,TE+1,8)];print('ground over tunnel floor',[round(c) for c in cov])
# streets
ST=[];EC=EX.buffer(1.5);poly={}
prio=['hill_up','hill_down','hill_east','hill_north','temple_n','temple_s','temple_w','garden_1','garden_2','nw_1','nw_2','nw_3','ne_1','ne_2','yokocho']
def longest(g): return max(g.geoms,key=lambda t:t.length) if hasattr(g,'geoms') else g
# lanes that stopped short of a street run on to it
def reach(n,k):
    w,l,kd=LN[n];c=list(l.coords);p,q=(c[0],c[3]) if k==0 else (c[-1],c[-4]);d=EX.distance(Point(p))
    if .5<d<70:
        u=np.array(p)-np.array(q);u/=np.hypot(*u);e=tuple(np.array(p)+u*(d*2.5+25));c=[e]+c if k==0 else c+[e];LN[n]=(w,LineString(c),kd)
for n,k in(('hill_up',0),('hill_down',1),('hill_east',1),('hill_north',1),('temple_n',1),('nw_1',0),('ne_1',1),('ne_2',1),('garden_2',1)): reach(n,k)
w,l,k=LN['nw_3'];c=list(l.coords);LN['nw_3']=(w,LineString(c+[(-2040,-812),(-2100,-778)]),k)
def Y(n,p):
    if n in RD:
        w,q,s,y=RD[n];l=LP[n];d=l.project(p)
        if l.distance(p)<2: return float(np.interp(d,s,y))
    return H(p.x,p.y)
def flags(P,w,oth):
    f=[]
    for a,b in zip(P,P[1:]):
        d=math.hypot(b[0]-a[0],b[1]-a[1]);dx,dz=(b[0]-a[0])/d,(b[1]-a[1])/d;v=0
        for bit,sd in((1,1),(2,-1)):
            at=lambda t,o:Point(a[0]+(b[0]-a[0])*t-dz*sd*o,a[1]+(b[1]-a[1])*t+dx*sd*o)
            if not any(oth.contains(at(t,w/2+.5)) for t in(.1,.5,.9)): v|=bit
            if not any(oth.contains(at(t,o)) for t in(0,.5,1) for o in(w/2+.5,w/2+3)):
                y=(a[2]+b[2])/2;lo=min(H(at(.5,o).x,at(.5,o).y) for o in(w/2+12,w/2+18))
                if y-lo>2.2: v|=bit*32
        if not oth.contains(Point((a[0]+b[0])/2,(a[1]+b[1])/2)): v|=16
        f.append(v)
    return f
def cutline(g,step):
    C_=list(g.simplify(.3).coords);P=[C_[0]]
    for a,b in zip(C_,C_[1:]):
        d=math.hypot(b[0]-a[0],b[1]-a[1]);k=max(1,round(d/step));P+=[(a[0]+(b[0]-a[0])*i/k,a[1]+(b[1]-a[1])*i/k) for i in range(1,k+1)]
    Q=[P[0]]
    for p in P[1:-1]:
        if min(math.dist(p,Q[-1]),math.dist(p,P[-1]))>5: Q.append(p)
    return Q+[P[-1]]
STP=unary_union([LN[n][1].buffer(LN[n][0]/2+1) for n in LN if LN[n][2]=='stairs'])
for n in prio:
    w,l,k=LN[n];cut=EC.union(TOPP)
    for pn,(pw,pl) in poly.items():
        if pl.distance(l)<pw/2: cut=cut.union(pl.buffer(max(pw/2-4,2),cap_style=2))
    poly[n]=(w,longest(l.difference(cut)))
AS={n:g.buffer(w/2,cap_style=2) for n,(w,g) in poly.items()}
for n in prio:
    w,g=poly[n];Q=cutline(g,16);lift=.06 if n.startswith('hill_') and n[5:] in('up','down') else .04
    pts=[[round(p[0],2),round(p[1],2),round(Y(n,Point(p))+lift,3),0] for p in Q];oth=prep(unary_union([a for m_,a in AS.items() if m_!=n]+[EX,STP,TOPP]).buffer(.5))
    ST.append(dict(id='kita_'+n,w=w,c=0 if n in('hill_up','hill_down') else 3 if n=='yokocho' else 1,p=pts,f=flags(pts,w,oth),e=[int(EX.distance(Point(p))<3) for p in(Q[0],Q[-1])]))
Q=cutline(tl,14);pts=[[round(p[0],2),round(p[1],2),round(tf(p[0])+.06,3),0] for p in Q];ST.append(dict(id='kita_tunnel',w=28,c=0,t=1,p=pts,f=[16]*(len(pts)-1),e=[1,1]))
gr=[(round(max(abs(a[2]-b[2])/math.dist(a[:2],b[:2]) for a,b in zip(s['p'],s['p'][1:]))*100,1),s['id'][5:],s['e'],round(LineString([q[:2] for q in s['p']]).length)) for s in ST];print(gr)
# stairs: steps of 0.9; walls along both sides; posts
steps=[];walls=[];posts=[];CC=unary_union([a.buffer(.3) for a in AS.values()]+[EX.buffer(12.5),TOPP]);FT=[]
for n in('stairs_grand','stairs_south','stairs_salon','stairs_east','stairs_back','garden_3'):
    w,l,k=LN[n];cut=CC
    if n=='stairs_salon': cut=cut.union(LN['stairs_grand'][1].buffer(8.4,cap_style=2))
    g=l.difference(cut)
    for q in getattr(g,'geoms',[g]):
        if q.length<7: continue
        FT.append(q.buffer(w/2,cap_style=2));N=max(8,int(q.length));t=np.linspace(0,q.length,N+1);pt=[q.interpolate(a) for a in t]
        y=np.array([H(p.x,p.y) for p in pt]);y=gaussian_filter(y,4,mode='nearest')
        for e in(0,-1): # ends meet what lies there
            p=pt[e];o=[(poly[m_][1].distance(p),m_) for m_ in poly]+[(TOPP.distance(p)+4,'plaza')];d,m_=min(o)
            y[e]=PY if m_=='plaza' and TOPP.distance(p)<2 else Y(m_,poly[m_][1].interpolate(poly[m_][1].project(p))) if m_ in poly and d<poly[m_][0]/2+3 else y[e]
        y=np.r_[y[0],gaussian_filter(y,2,mode='nearest')[1:-1],y[-1]];i=0
        while i<N:
            j=i+1
            while j<N and abs(y[j]-y[i])<.88 and t[j]-t[i]<12: j+=1
            a,b=pt[i],pt[j];d=max(math.hypot(b.x-a.x,b.y-a.y),.1);steps.append([round((a.x+b.x)/2,2),round((a.y+b.y)/2,2),round(max(y[i],y[j])*.5+min(y[i],y[j])*.5+.12,2),round(d,2),round((b.x-a.x)/d,4),round((b.y-a.y)/d,4),w]);i=j
        kk=max(1,round(q.length/13));ix=[round(i*N/kk) for i in range(kk+1)]
        for a,b in zip(ix,ix[1:]):
            A_,B_=pt[a],pt[b];d=math.hypot(B_.x-A_.x,B_.y-A_.y);nx,nz=-(B_.y-A_.y)/d,(B_.x-A_.x)/d
            for s in(-1,1):
                o=s*(w/2+.6);e=[A_.x+nx*o,A_.y+nz*o,B_.x+nx*o,B_.y+nz*o];mid=Point((e[0]+e[2])/2,(e[1]+e[3])/2)
                if n!='stairs_salon' and LN['stairs_salon'][1].distance(mid)<9 or n=='stairs_salon' and s==1 and -262<mid.y<-200 and False: continue
                if n=='stairs_grand' and s==1 and False: continue
                if any(pg[1].buffer(-1).intersects(LineString([e[:2],e[2:]])) for pg in pads if pg[0] in('salon',)): continue
                walls.append([round(e[0],2),round(e[1],2),round(y[a],2),round(e[2],2),round(e[3],2),round(y[b],2)])
        gap=15 if n=='stairs_grand' else 22;c=0
        for d_ in np.arange(4,q.length-1,gap):
            i=min(int(d_/q.length*N),N-1);A_,B_=pt[i],pt[i+1];d=math.hypot(B_.x-A_.x,B_.y-A_.y);nx,nz=-(B_.y-A_.y)/d,(B_.x-A_.x)/d
            for s in((-1,1) if n=='stairs_grand' else ((-1,) if c%2 else (1,))):
                o=s*(w/2+.6);posts.append([round(A_.x+nx*o,2),round(A_.y+nz*o,2),round(y[i]+1.5,2),round(math.degrees(math.atan2(nx*s,nz*s)))])
            c+=1
print('steps',len(steps),'walls',len(walls),'posts',len(posts),'highest step',max(round(abs(a[2]-b[2]),2) for a,b in zip(steps,steps[1:]) if math.dist(a[:2],b[:2])<(a[3]+b[3])/2+.5))
SA=unary_union(FT)
# alley posts, bollards at the foot of stairs that meet a street
w,g=poly['yokocho']
for i,d_ in enumerate(np.arange(8,g.length-6,17)):
    p,a=g.interpolate(d_),g.interpolate(d_+1);s=1 if i%2 else -1;nx,nz=-(a.y-p.y)*s,(a.x-p.x)*s;posts.append([round(p.x+nx*6.3,2),round(p.y+nz*6.3,2),round(H(p.x+nx*6.3,p.y+nz*6.3),2),round(math.degrees(math.atan2(nx,nz)))])
boll=[]
for n in('stairs_grand','stairs_south'):
    w,l,_=LN[n];q=longest(l.difference(EX.buffer(9)));p,a=q.interpolate(0),q.interpolate(1);nx,nz=-(a.y-p.y),(a.x-p.x)
    for o in np.arange(-w/2+1,w/2,4.6): boll.append([round(p.x+nx*o,1),round(p.y+nz*o,1)])
# tunnel box: covered part in pieces, open cuttings with walls as high as the ground beside them
cent=lambda x:tl.interpolate(tl.project(Point(x,np.interp(x,[-1484,-1062,-980],[-436,-446,-447]))))
tun=[]
xs_=[x0_+15.5]+list(np.linspace(x0_+15.5,TW-6,6)[1:])+list(np.linspace(TW,TE,19))+list(np.linspace(TE+6,x1_-15.5,10))
for a,b in zip(xs_,xs_[1:]):
    if abs(b-a-6)<.01 and (abs(a-(TW-6))<.1 or abs(a-TE)<.1): cv_=2
    else: cv_=1 if a>=TW-.1 and b<=TE+.1 else 0
    p,q=cent(a),cent(b);tp=[0,0]
    if cv_==0: tp=[max(H((p.x+q.x)/2,(p.y+q.y)/2+s*o) for o in(18,20,23)) for s in(-1,1)]  # north, south
    tun.append([round(p.x,2),round(p.y,2),round(tf(p.x),2),round(q.x,2),round(q.y,2),round(tf(q.x),2),cv_,round(max(tp[0],tf((a+b)/2)+.4),2),round(max(tp[1],tf((a+b)/2)+.4),2)])
gates=[[round(cent(TW-3).x,2),round(cent(TW-3).y,2),round(tf(TW-3),2),-1],[round(cent(TE+3).x,2),round(cent(TE+3).y,2),round(tf(TE+3),2),1]]
# yards
yards=[]
def yard(k,b,kind,y=None): yards.append([*[round(v,1) for v in b],round((LV[k] if y is None else y)+.1,2),kind])
for i in range(2):
    for j in range(2): yard('plaza',(-1335+55*i,-372+55*j,-1280+55*i,-317+55*j),3)
yard('salon',(-1419,-262,-1372,-200),1);yard('temple',(-1640,-594,-1552,-541),2);yard('arcade',(-1597,-733,-1537,-666),1);yard('bath',(-1468,-982,-1394,-908),1);yard('music',(-1210,-964,-1105,-868),1);yard('play',(-1370,-740,-1318,-690),2);yard('inn',(-1407,-374,-1341,-313),1)
rail=[];OP=unary_union([a.buffer(1) for a in AS.values()]+[SA.buffer(2)])
ring=LineString(TOPP.exterior.coords).difference(OP)
for g_ in ring.geoms:
    c=list(g_.coords)
    for a,b in zip(c,c[1:]):
        k=max(1,round(math.dist(a,b)/30))
        for i in range(k):
            p=[a[0]+(b[0]-a[0])*i/k,a[1]+(b[1]-a[1])*i/k];q=[a[0]+(b[0]-a[0])*(i+1)/k,a[1]+(b[1]-a[1])*(i+1)/k]
            if math.dist(p,q)>2: rail.append([round(v,2) for v in p+q]+[round(PY+.1,2)])
bays=[[round(-1331+12.5*i,1),-284,-264] for i in range(9)];bays=[b for b in bays if not SA.buffer(1).intersects(box(b[0]-1,-284,b[0]+1,-264))]
# ponds, paths, benches
pond=[]
for q,y in ponds:
    st=[];z=q.bounds[1]+2
    while z<q.bounds[3]:
        t=q.intersection(LineString([(-2100,z),(-1700,z)]))
        for g_ in getattr(t,'geoms',[t]):
            if g_.length>4: st.append([round(g_.bounds[0],1),round(g_.bounds[2],1),round(z,1)])
        z+=4
    pond.append(dict(y=round(y-.7,2),strips=st,stones=[[round(p.x,1),round(p.y,1),round(random.uniform(2.5,5.5),1)] for p in [q.exterior.interpolate(t) for t in np.arange(0,q.exterior.length,8)]]))
NO=unary_union([EX.buffer(12)]+[a.buffer(1) for a in AS.values()]+[q.buffer(3) for q,_ in ponds]+[SA.buffer(1),box(-1822,-944,-1778,-908)]+[box(*y[:4]) for y in yards]+[box(-1772,-797,-1643,-666)])
raw=[[(-1893,-938),(-1897,-905),(-1870,-884),(-1830,-886),(-1800,-898),(-1760,-888),(-1720,-900),(-1690,-912)],[(-1800,-905),(-1802,-870),(-1812,-845),(-1820,-770)],[(-1760,-890),(-1750,-920),(-1735,-935)],[(-1955,-125),(-1930,-112),(-1895,-112),(-1862,-130),(-1858,-165),(-1890,-172),(-1925,-168),(-1955,-125)],[(-1895,-114),(-1890,-80),(-1888,-70)],[(-1860,-140),(-1830,-150),(-1790,-165)],[(-1600,-541),(-1598,-520)],[(-1370,-715),(-1400,-725),(-1436,-730)]]
paths=[]
for q in raw:
    l=LineString(spl(q,60)).difference(NO)
    for g_ in getattr(l,'geoms',[l]):
        if g_.length>9:
            k=max(1,round(g_.length/8));paths.append([[round(p.x,1),round(p.y,1)] for p in [g_.interpolate(i/k,normalized=True) for i in range(k+1)]])
bench=[]
for p in paths:
    g_=LineString(p)
    for d_ in np.arange(20,g_.length-6,60): q,a=g_.interpolate(d_),g_.interpolate(d_+1);nx,nz=-(a.y-q.y),(a.x-q.x);bench.append([round(q.x+nx*5.5,1),round(q.y+nz*5.5,1),round(-nx,3),round(-nz,3)])
bench+=[[x,-276+0,0,1] for x in ()]
lamps=[]
opn=unary_union([LineString([(t[0],t[1]),(t[3],t[4])]).buffer(20) for t in tun if t[6]!=1])
bad=prep(unary_union([EX.buffer(12)]+[a.buffer(1.5) for a in AS.values()]+[SA.buffer(2),TOPP,opn]+[box(*y[:4]) for y in yards]))
for n,(w,g_) in poly.items():
    if n=='yokocho': continue
    for i,d_ in enumerate(np.arange(22,g_.length-10,58)):
        p,a=g_.interpolate(d_),g_.interpolate(d_+1)
        for s in((1,-1) if i%2 else (-1,1)):
            nx,nz=-(a.y-p.y)*s,(a.x-p.x)*s;q=(p.x+nx*(w/2+3.2),p.y+nz*(w/2+3.2))
            if not bad.contains(Point(q)): lamps.append([round(q[0],1),round(q[1],1),round(math.degrees(math.atan2(nx,nz)))]);break
for x,z in((-1331,-368),(-1229,-368),(-1229,-266),(-1331,-266)): lamps.append([x,z,45])
# surface: cells of 4 that may change (run lengths), heights on a grid of 8
AR_=box(-2076,-1002,-1000,-68);ok=np.zeros((255,276),bool);ec=prep(EX.buffer(14).union(box(-1772,-797,-1643,-666)))
MX,MZ=-2100,-1020
for b in range(255):
    for a in range(276): x,z=MX+a*4+2,MZ+b*4+2;ok[b,a]=AR_.contains(Point(x,z)) and not ec.contains(Point(x,z))
rle=[]
for b in range(255):
    r=[];a=0
    while a<276:
        if ok[b,a]:
            s=a
            while a<276 and ok[b,a]: a+=1
            r+=[s,a-1]
        a+=1
    rle.append(r)
GN,GM=139,129;s='';lo_=20
for b in range(GM):
    for a in range(GN):
        v=min(4095,max(0,round((H(MX+a*8,MZ+b*8)-lo_)/80*4095)));s+=B64[v//64]+B64[v%64]
regions=[[x,z,x+284,z+256] for x in range(-2100,-964,284) for z in range(-1020,4,256)]
D_=dict(regions=regions,grid=[MX,MZ,GN,GM,lo_,80],ok=rle,streets=ST,steps=steps,walls=walls,posts=posts,bollards=boll,tunnel=tun,gates=gates,yards=yards,rail=rail,bays=bays,ponds=pond,paths=paths,bench=bench,lamps=lamps)
json.dump(D_,open(D+'kita_ground.json','w'),separators=(',',':'));open(D+'kita_heights.txt','w').write(s)
print('json',os.path.getsize(D+'kita_ground.json'),'heights',len(s),'cells',int(ok.sum()),'lamps',len(lamps),'yards',len(yards),'rail',len(rail),'paths',len(paths),'bays',len(bays),'ponds',[(p['y'],len(p['strips'])) for p in pond])
pickle.dump(dict(HH=kbase.HH,AS=AS,SA=SA,poly=poly,TW=TW,TE=TE,yards=yards,opn=opn,LV=LV),open('kg.pkl','wb'))
im=np.full((1020,1080,3),(96,140,110),np.uint8);P_=lambda c:((np.array(c)[:,:2]-[-2110,-1030])).astype(int)
def dr(g_,c):
    for q in getattr(g_,'geoms',[g_]): cv2.fillPoly(im,[P_(r.coords) for r in [q.exterior]+list(q.interiors)],c)
hh=np.array([[H(x-2110,z-1030) for x in range(0,1080,6)] for z in range(0,1020,6)]);im=cv2.resize(cv2.applyColorMap(np.clip((hh-28)*6,0,255).astype(np.uint8),cv2.COLORMAP_SUMMER),(1080,1020))
dr(EX,(60,56,52));
for a in AS.values(): dr(a,(110,110,120))
for y in yards: dr(box(*y[:4]),(170,190,200))
for w_ in walls: cv2.line(im,*[tuple(map(int,(w_[i]+2110,w_[i+1]+1030))) for i in(0,3)],(0,0,160),1)
for t in steps: cv2.circle(im,(int(t[0]+2110),int(t[1]+1030)),1,(255,255,255),-1)
for t in tun: cv2.line(im,(int(t[0]+2110),int(t[1]+1030)),(int(t[3]+2110),int(t[4]+1030)),((0,200,255),(255,0,200),(0,0,255))[t[6]],4)
for t in lamps: cv2.circle(im,(int(t[0]+2110),int(t[1]+1030)),3,(0,255,255),-1)
for p in paths: cv2.polylines(im,[P_(p)],False,(200,220,240),4)
for q,_ in ponds: dr(q,(170,130,50))
for s_ in ST:
    for i,(a,b,f) in enumerate(zip(s_['p'],s_['p'][1:],s_['f'])):
        d=math.dist(a[:2],b[:2]);nx,nz=-(b[1]-a[1])/d,(b[0]-a[0])/d
        for bit,sd in((32,1),(64,-1)):
            if f&bit: o=sd*s_['w']/2;cv2.line(im,(int(a[0]+nx*o+2110),int(a[1]+nz*o+1030)),(int(b[0]+nx*o+2110),int(b[1]+nz*o+1030)),(0,0,255),2)
    for k in(0,1):
        if s_['e'][k]: p=s_['p'][-k];cv2.circle(im,(int(p[0]+2110),int(p[1]+1030)),4,(0,0,255),-1)
cv2.imwrite('/tmp/kg.png',im)
hh=kbase.HH;print('max',hh.max(),'at',np.unravel_index(hh.argmax(),hh.shape));m=mask(AR_)&~mask(EX.buffer(14));gz,gx=np.gradient(hh,C);g=np.hypot(gx,gz);print('slopes in the blocks: median %.2f 95%% %.2f max %.2f'%(np.median(g[m]),np.percentile(g[m],95),g[m].max()));j,i=np.where((g>.9)&m);print('steepest near',sorted({(int(X0+a*C)//40*40,int(Z0+b*C)//40*40) for a,b in zip(i,j)}))
s_=[s for s in ST if s['id']=='kita_hill_north'][0];print(s_['p'][-3:],EX.distance(Point(s_['p'][-1][:2])),[ (k,round(ex[k].distance(Point(s_['p'][-1][:2])),1)) for k in ex][:4])
print('music rim',[round(H(x,z)) for x,z in((-1215,-990),(-1100,-990),(-1090,-930),(-1215,-930),(-1160,-994),(-1160,-985))],'raw',[round(gy(x,z)) for x,z in((-1215,-990),(-1100,-990),(-1090,-930),(-1215,-930),(-1160,-994),(-1158,-932))])

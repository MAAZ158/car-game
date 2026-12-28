# Kita, step 2: buildings on the finished hill (surface and roads from ground.py: kg.pkl); writes Data/kita_buildings.json
from kbase import *
import pickle
from shapely.prepared import prep
random.seed(31)
K=pickle.load(open('kg.pkl','rb'));HH=K['HH'];AS,SA,poly,yards,opn=[K[k] for k in('AS','SA','poly','yards','opn')]
g0=json.load(open(D+'kita_ground.json'));PL=pickle.load(open('plan.pkl','rb'))
import kbase;kbase.HH=HH;H=kbase.H
SZ=dict(House=(26,32),House_B=(26,32),HillHouse=(30.2,30.4),Bar=(17.6,21.4),Shop=(20.7,36.8),RowHouse=(20.7,36.9),CornerStore=(28,28),ModernHouse=(24,28),OldHouse=(30,30),Apartment=(46,32),Storehouse=(18.7,28.6),Inn=(62,54),Salon=(34,28),Arcade=(61,50.3),BathHouse=(58,60),MusicHall=(84,76),TeaHouse=(42,30),FireTower=(26,26),TempleHall=(50,42),Playground=(36,26))
def rect(x,z,w,d,a): return affinity.translate(affinity.rotate(box(-w/2,-d/2,w/2,d/2),-a,origin=(0,0)),x,z)
def W(x,z,a,u,v): a=math.radians(a);return x+math.cos(a)*u+math.sin(a)*v,z-math.sin(a)*u+math.cos(a)*v
PONDS=unary_union([unary_union([box(s[0],s[2]-2,s[1],s[2]+2) for s in p['strips']]) for p in g0['ponds']]);PATH=unary_union([LineString(p).buffer(3.4) for p in g0['paths']])
YU=unary_union([box(*y[:4]) for y in yards]);TOPP=box(-1335,-372,-1225,-262)
lampP=[Point(l[0],l[1]) for l in g0['lamps']]+[Point(p[0],p[1]) for p in g0['posts']];LPU=unary_union([p.buffer(2.2) for p in lampP])
lanes=unary_union([a.buffer(2.2) for a in AS.values()])
hard=unary_union([EX.buffer(13.5),lanes,SA.buffer(2.6),opn,PONDS.buffer(4),PATH,YU.buffer(2.5),LPU,box(-1772,-797,-1643,-666)]);hk=prep(hard)
tea=box(-1900,-968,-1690,-855);plum=box(-1962,-182,-1795,-92)
AREA=box(-2068,-994,-1004,-74)
IT=[];OCC=[];YD=[]
def put(k,x,z,a,look,y,fr): IT.append([k,round(x,1),round(z,1),round(y,2),round(a,1),look,round(fr,2)]);q=rect(x,z,*SZ[k],a);OCC.append(q);return q
LV=K['LV']
for k,x,z,a,y in(('Inn',-1377,-346,180,LV['inn']),('Salon',-1388,-232,90,LV['salon']),('Arcade',-1568,-700,-90,LV['arcade']),('BathHouse',-1431,-945,90,LV['bath']),('MusicHall',-1157.5,-922,180,LV['music']),('TempleHall',-1600,-572,180,LV['temple']),('FireTower',-1290,-358.6,0,LV['plaza']),('Playground',-1344,-715,90,LV['play'])): put(k,x,z,a,0,y+.1,-1)
put('TeaHouse',-1800,-926,90,0,LV['tea'],H(-1816,-926));SP=len(IT)
# streets: middle line, half width to the walkable edge
RW=[(n,g,w/2+(5.5 if n=='yokocho' else 0)*0) for n,(w,g) in poly.items()]
for i in('kita_1','kita_2','kita_3','kita_r1','drift_loop','market_st','alley_k1','hanazono_rd'):
    if i in ex: RW.append((i,line[i],gl[i]['width']/2+0))
old=set(ex);ROADA=unary_union([EX]+list(AS.values()))
def level(q,fx,fz):
    b=q.bounds;P=[H(x,z) for x in np.linspace(b[0],b[2],6) for z in np.linspace(b[1],b[3],6) if q.contains(Point(x,z))];hf=H(fx,fz);m=float(np.mean(P));return max(hf,min(m,hf+3))+.12,min(P),max(P),hf
cnt={};last=[None]
def attempt(k,x,z,a,gap,ln=None):
    w,d=SZ[k];q=rect(x,z,w,d,a)
    if not AREA.contains(q) or hk.intersects(q) or tea.intersects(q) or plum.intersects(q): return False
    for o in OCC:
        if o.distance(q)<gap: return False
    fx,fz=W(x,z,a,0,-d/2-1.5);y,lo,hi,hf=level(q,fx,fz)
    if y-lo>13 or hi-y>9: return False
    put(k,x,z,a,random.randrange(12),y,hf);cnt[k]=cnt.get(k,0)+1;last[0]=k
    # way from the front to the street
    if k!='Bar':
        o=(-math.sin(math.radians(a)),-math.cos(math.radians(a)));u={'HillHouse':0}.get(k,0);sx,sz=W(x,z,a,u,-d/2)
        for t in np.arange(1,34,.5):
            p=Point(sx+o[0]*t,sz+o[1]*t)
            if ROADA.buffer(.1).contains(p) or SA.contains(p):
                l=LineString([(sx,sz),p])
                if t>1.4 and not any(r is not OCC[-1] and r.intersects(l.buffer(3)) for r in OCC) and not opn.intersects(l) and LPU.distance(l)>1.5: YD.append([round(p.x,2),round(p.y,2),round(sx,2),round(sz,2),len(IT),12 if k in('CornerStore','Shop') else 9 if k=='Apartment' else 6])
                break
    return True
def kinds(x,z,main,dh):
    if dh>5.5: c=['HillHouse','HillHouse','HillHouse','House','House_B']
    elif main: c=['Shop','Shop','RowHouse','CornerStore','Shop','House','RowHouse','Bar','Shop','House_B']
    else: c=['House','House_B','House','OldHouse','HillHouse','House_B','ModernHouse','House','Storehouse','RowHouse','Apartment']
    c=[k for k in c if k!=last[0] or random.random()<.3]
    if cnt.get('Apartment',0)>=7: c=[k for k in c if k!='Apartment']
    if cnt.get('CornerStore',0)>=7: c=[k for k in c if k!='CornerStore']
    if cnt.get('ModernHouse',0)>=12: c=[k for k in c if k!='ModernHouse']
    if cnt.get('Storehouse',0)>=13: c=[k for k in c if k!='Storehouse']
    if cnt.get('RowHouse',0)>=24: c=[k for k in c if k!='RowHouse']
    return c or ['House']
def dhh(x,z): v=[H(x+a,z+b) for a in(-13,0,13) for b in(-13,0,13)];return max(v)-min(v)
# 1. bars along the lantern alley, both sides, a little apart so that the posts stand free
w,g=poly['yokocho'];PST=[Point(p[0],p[1]) for p in g0['posts']]
for s in(-1,1):
    t=10
    while t<g.length-8:
        p,q=g.interpolate(t),g.interpolate(min(t+1,g.length));dx,dz=q.x-p.x,q.y-p.y;n=math.hypot(dx,dz);nx,nz=-dz/n*s,dx/n*s;a=math.degrees(math.atan2(nx,nz));o=8.0+random.choice([0,0,.8,1.6])+21.4/2;x,z=p.x+nx*o,p.y+nz*o;q=rect(x,z,*SZ['Bar'],a)
        okk=not unary_union([EX.buffer(9),*[v.buffer(1.5) for m,v in AS.items() if m!='yokocho'],YU,PATH.buffer(-1)]).intersects(q) and all(o_.distance(q)>1 for o_ in OCC) and all(q.distance(l)>.4 for l in lampP)
        if okk:
            fx,fz=W(x,z,a,0,-13);y,lo,hi,hf=level(q,fx,fz);put('Bar',x,z,a,random.randrange(12),max(hf,H(p.x,p.y))+.05,hf);cnt['Bar']=cnt.get('Bar',0)+1;t+=random.choice([18.8,19.5,22,27])
        else: t+=2
nb=len(IT)
# 2. rows along the streets; main street first
order=['kita_3','hill_up','hill_down','ne_2','temple_n','nw_3','kita_2','kita_r1','kita_1','market_st','drift_loop'];RW.sort(key=lambda r:order.index(r[0]) if r[0] in order else 50)
stairsL=[]
for q in getattr(SA,'geoms',[SA]):
    pass
for rid,l,half in RW:
    if rid=='yokocho': continue
    e=half+(13.8 if rid in old else 2.6)
    for g_ in getattr(l.intersection(AREA.buffer(60)),'geoms',[l.intersection(AREA.buffer(60))]):
        for s in(-1,1):
            t=random.uniform(12,24)
            while t<g_.length-8:
                done=False
                for _ in range(7):
                    p=g_.interpolate(t+13);q=g_.interpolate(min(t+14,g_.length));dx,dz=q.x-p.x,q.y-p.y;n=math.hypot(dx,dz)
                    if n<.1: break
                    nx,nz=-dz/n*s,dx/n*s;main=rid in('kita_3',);k=random.choice(kinds(p.x+nx*(e+15),p.y+nz*(e+15),main,dhh(p.x+nx*(e+16),p.y+nz*(e+16))));w,d=SZ[k];sb=random.choice([.6,1,2,4,6.5,9]) if not main else random.choice([.4,.8,1.6]);a=math.degrees(math.atan2(nx,nz))+random.choice([0,0,random.uniform(-4,4)])
                    if attempt(k,p.x+nx*(e+sb+d/2),p.y+nz*(e+sb+d/2),a,random.choice([1.5,2.5,4])): t+=w+random.choice([2,3,4,7,13,22] if not main else [1.6,2,2.6,4]);done=True;break
                if not done: t+=7
n1=len(IT)
# 3. second rows: the real outlines of the quarter first, then gaps
cand=[(q.centroid.x,q.centroid.y,q) for q,k,h in PL['HO'] if k in('wood','white','flat','shop')]
def face(x,z):
    r=min(RW,key=lambda r:r[1].distance(Point(x,z)));p=r[1].interpolate(r[1].project(Point(x,z)));return math.degrees(math.atan2(x-p.x,z-p.y))
for x,z,q in cand:
    c=list(q.minimum_rotated_rectangle.exterior.coords);b=math.degrees(math.atan2(-(c[1][1]-c[0][1]),c[1][0]-c[0][0]));f=face(x,z);a=min((b+90*i for i in range(4)),key=lambda v:abs((v-f+180)%360-180))
    for k in random.sample(kinds(x,z,False,dhh(x,z)),2):
        if attempt(k,x,z,a,3): break
n2=len(IT)
for _ in range(14000):
    if len(IT)>=248: break
    x,z=random.uniform(-2060,-1010),random.uniform(-988,-80);f=face(x,z)+random.uniform(-12,12);attempt(random.choice(kinds(x,z,False,dhh(x,z))),x,z,f,random.choice([5,7,11]))
print('buildings',len(IT),'special',SP,'alley',nb-SP,'rows',n1-nb,'real outlines',n2-n1,'gaps',len(IT)-n2,cnt,'ways',len(YD))
U=unary_union([o.buffer(2.5) for o in OCC]);YP=unary_union([LineString([y[:2],y[2:4]]).buffer(y[5]/2+1,cap_style=2) for y in YD])
solid=unary_union([hard,U,YP]);pr=prep(solid);trees=[]
def tr(x,z,k,s,gap):
    if pr.contains(Point(x,z)) or solid.distance(Point(x,z))<1.6 or any(math.hypot(x-t[0],z-t[1])<gap for t in trees) or not AREA.contains(Point(x,z)): return
    trees.append([round(x,1),round(z,1),k,round(s,2)])
def many(n,b,ks,gap,s):
    m=len(trees)
    for _ in range(n*25):
        if len(trees)-m>=n: break
        tr(random.uniform(b[0],b[2]),random.uniform(b[1],b[3]),random.choice(ks),random.uniform(*s),gap)
# 1 maple 2 pine 3 zelkova 4 plum
many(16,tea.bounds,[1,1,2,3],15,(.55,.85));many(17,plum.bounds,[4,4,4,2],14,(.5,.7));many(8,(-1645,-600,-1520,-535),[2,1],13,(.6,.9));many(44,(-1450,-525,-1090,-125),[1,1,2,3],14,(.5,.85));many(90,(-2066,-990,-1006,-76),[1,1,2,3,3],17,(.45,.75))
bushes=[]
for _ in range(9000):
    if len(bushes)>=150: break
    x,z=random.uniform(-2060,-1008),random.uniform(-988,-78);p=Point(x,z)
    if random.random()<.75 and U.distance(p)>4: continue
    if pr.contains(p) or solid.distance(p)<1.2: continue
    bushes.append([round(x,1),round(z,1),round(random.uniform(1.3,2.3),1)])
walls=[]
for it,o in list(zip(IT,OCC))[nb:]:
    if random.random()<.5:
        w,d=SZ[it[0]];s=random.choice([-1,1]);p,q=W(it[1],it[2],it[4],s*(w/2+2.2),-d/2+1),W(it[1],it[2],it[4],s*(w/2+2.2),d/2+4);l=LineString([p,q])
        if hk.intersects(l.buffer(1)) or YP.intersects(l.buffer(1)) or any(l.buffer(.8).intersects(k) for k in OCC): continue
        walls.append([round(v,1) for v in(*p,*q)]+[random.choice([1,1,2])])
vend=[]
for it in IT[nb:]:
    if it[0] in('CornerStore','Shop','RowHouse','House') and random.random()<.2 and len(vend)<14:
        w,d=SZ[it[0]];x,z=W(it[1],it[2],it[4],random.choice([-1,1])*(w/2-3),-d/2-2.2);p=Point(x,z)
        if not ROADA.buffer(1.5).contains(p) and not any(o.contains(p) for o in OCC): vend.append([round(x,1),round(z,1),it[3],it[4]])
poles=[]
for n in('nw_1','nw_2','temple_w','temple_s','garden_1','ne_1','ne_2','hill_east','garden_2'):
    w,g_=poly[n];row=[];sd=random.choice([-1,1])
    for d_ in np.arange(14,g_.length-10,62):
        for sh in(0,6,-6,11,-11,17):
            t=min(max(d_+sh,4),g_.length-4);p,q=g_.interpolate(t),g_.interpolate(t+1);nx,nz=-(q.y-p.y)*sd,(q.x-p.x)*sd;x,z=p.x+nx*(w/2+1.7),p.y+nz*(w/2+1.7);o=Point(x,z)
            if not EX.buffer(13).contains(o) and not any(v.buffer(1.2).contains(o) for v in AS.values()) and U.distance(o)>0 and not SA.buffer(2).contains(o) and all(o.distance(v)>3 for v in lampP) and not YP.contains(o): row.append([round(x,1),round(z,1),round(q.x-p.x,3),round(q.y-p.y,3)]);break
    if len(row)>1: poles.append(row)
# strings of small red lanterns across the alley
w,g_=poly['yokocho'];strings=[]
for d_ in np.arange(14,g_.length-8,19): p,q=g_.interpolate(d_),g_.interpolate(d_+1);nx,nz=-(q.y-p.y)*8.6,(q.x-p.x)*8.6;strings.append([round(p.x-nx,2),round(p.y-nz,2),round(p.x+nx,2),round(p.y+nz,2),round(H(p.x,p.y),2)])
gates=[[-1457,-300.5,90],[-1425,-301,90],[-1393,-302.5,90]]
carts=[]
for k,x,z,a in(('Cart_Oden',-1242,-300,90),('Cart_Sweets',-1242,-285,90),('Cart_Soba',-1410,-206,0)): carts.append([k,x,z,a,(LV['plaza'] if x>-1330 else LV['salon'])+.1])
out=dict(items=IT,ways=YD,trees=trees,bushes=bushes,walls=walls,vend=vend,poles=poles,strings=strings,gates=gates,carts=carts,bridge=[-1903,-140,0,round(g0['ponds'][1]['y']+.55,2)])
s=json.dumps(out,separators=(',',':'));open(D+'kita_buildings.json','w').write(s);pickle.dump(dict(OCC=OCC,IT=IT),open('kb.pkl','wb'))
print('json',len(s),'trees',len(trees),'bushes',len(bushes),'walls',len(walls),'vend',len(vend),'poles',sum(map(len,poles)),'strings',len(strings),[round(v) for v in PONDS.geoms[1].bounds] if hasattr(PONDS,'geoms') else '')
bad=[(a[0],b[0]) for i,(a,o) in enumerate(zip(IT,OCC)) for b,p in list(zip(IT,OCC))[:i] if o.intersection(p).area>.5];print('overlaps',bad);print('on roads',[(i[0],i[1],i[2]) for i,o in zip(IT,OCC) if ROADA.intersection(o).area>.5])
S=1.7;im=np.full((int(960*S),int(1110*S),3),(92,140,112),np.uint8);P_=lambda c:((np.array(c)[:,:2]-[-2090,-1015])*S).astype(int)
def dr(g_,c,ln=None):
    for q in getattr(g_,'geoms',[g_]): cv2.fillPoly(im,[P_(r.coords) for r in [q.exterior]+list(q.interiors)],c)
hh=np.array([[H(x-2090,z-1015) for x in range(0,1110,6)] for z in range(0,960,6)]);im=cv2.resize(cv2.applyColorMap(np.clip((hh-28)*6,0,255).astype(np.uint8),cv2.COLORMAP_SUMMER),(im.shape[1],im.shape[0]));im=(im*.85).astype(np.uint8)
dr(EX.buffer(13),(150,156,160));dr(EX,(60,56,52))
for a in AS.values(): dr(a,(104,104,112))
for y in yards: dr(box(*y[:4]),(160,180,192))
dr(SA,(190,200,210));dr(PATH,(170,190,205));dr(PONDS,(150,120,50));dr(opn.buffer(-6),(70,80,140));dr(YP.buffer(-1),(170,180,188))
CL=dict(House=(70,86,120),House_B=(60,100,140),HillHouse=(120,150,190),Bar=(60,60,190),Shop=(70,130,190),RowHouse=(60,80,100),CornerStore=(170,200,220),ModernHouse=(200,200,200),OldHouse=(90,110,130),Apartment=(150,170,190),Storehouse=(220,225,230))
for it,o in zip(IT,OCC):
    dr(o,CL.get(it[0],(160,70,150)));cv2.polylines(im,[P_(o.exterior.coords)],True,(30,30,30),1,cv2.LINE_AA);f=W(it[1],it[2],it[4],0,-SZ[it[0]][1]/2+2);cv2.circle(im,tuple(P_([f])[0]),3,(120,230,255),-1)
for t in trees: cv2.circle(im,tuple(P_([t])[0]),int(9*t[3]*S),((40,90,200),(50,90,40),(60,130,80),(170,130,230))[t[2]-1],-1,cv2.LINE_AA)
for b in bushes: cv2.circle(im,tuple(P_([b])[0]),3,(50,110,60),-1)
for w_ in walls: cv2.line(im,*[tuple(P_([w_[i:i+2]])[0]) for i in(0,2)],(130,130,130) if w_[4]==1 else (40,90,50),2)
cv2.imwrite('/tmp/kb.png',im)

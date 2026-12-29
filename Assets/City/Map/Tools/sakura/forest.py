# Hanamori sakura forest: grown, not placed. Old trees first, then younger ones into the light that is left; density, age and colour follow slow noise.
# Writes Data/hanamori_forest.json and forest.pkl
from collections import Counter as Counter_
import sys,random,pickle,json;sys.path.insert(0,'/home/claude/kita')
from kbase import *
from shapely.prepared import prep
random.seed(1912);np.random.seed(1912)
X0F,Z0F,X1F,Z1F=-80,4030,4700,4735
rdS=[(LineString([(p[0],p[-1]) for p in r['points']]),r['width'],r['id']) for r in R if any(X0F-200<p[0]<X1F+200 and p[-1]>3900 for p in r['points'])]
print('roads',[i for _,_,i in rdS])
CIRC=(4354.2,4354.2,80,31) # turning circle at the end of sf_2: middle, outer edge, island
road=unary_union([l.buffer(w/2) for l,w,_ in rdS]+[Point(CIRC[:2]).buffer(CIRC[2])]);RL=unary_union([l for l,_,_ in rdS])
cm=cv2.cvtColor(cv2.imread(D+'colormap.png'),cv2.COLOR_BGR2RGB).astype(int)
def sand(x,z): p=cm[min(int((z+4750)/4),2374),min(int((x+4750)/4),2374)];return p[0]>p[1]
G=8;nx,nz=(X1F-X0F)//G+1,(Z1F-Z0F)//G+1
def noise(scale,seed):
    r=np.random.RandomState(seed);n=r.randn(nz+80,nx+80);n=cv2.GaussianBlur(n,(0,0),scale/G/2.2)[40:40+nz,40:40+nx];return (n-n.mean())/n.std()
dens=.6*noise(380,1)+.62*noise(150,2)+.3*noise(64,3);age=noise(520,4)*.8+noise(160,5)*.5;hue=noise(600,6)*.8+noise(120,7)*.5;edge=noise(130,8);dark=noise(480,9)*.8+noise(150,10)*.45
at=lambda f,x,z:float(f[min(max(int((z-Z0F)/G),0),nz-1),min(max(int((x-X0F)/G),0),nx-1)])
def spl(P,n=12):
    P=[np.array(p,float) for p in P];Q=[2*P[0]-P[1]]+P+[2*P[-1]-P[-2]];o=[]
    for i in range(1,len(Q)-2):
        a,b,c,d=Q[i-1:i+3]
        for t in np.linspace(0,1,n,endpoint=False): o.append(tuple(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)))
    return o+[tuple(P[-1])]
sf1=[l for l,w,i in rdS if i=='sf_1'][0]
def near(x): return min((sf1.interpolate(t) for t in np.arange(0,sf1.length,10)),key=lambda p:abs(p.x-x))
a,b,c=near(760),near(1330),near(1900)
trails=[LineString(spl([(a.x,a.y+36),(790,a.y+90),(860,a.y+128),(985,a.y+140),(1080,a.y+190),(1210,a.y+185),(1290,b.y+120),(b.x,b.y+36)])),LineString(spl([(b.x+60,b.y+36),(1440,b.y+110),(1580,b.y+165),(1690,b.y+150),(1790,b.y+215),(1900,b.y+200),(1960,c.y+120),(c.x+30,c.y+36)])),LineString(spl([(1210,a.y+185),(1260,a.y+250),(1390,a.y+275),(1440,b.y+110)]))]
TR=unary_union([t.buffer(6) for t in trails])
glades=[(985,a.y+158,46,30),(1690,b.y+168,58,34),(2650,4290,75,42),(3300,4480,60,46)]
def glade(x,z): return min((((x-g[0])/g[2])**2+((z-g[1])/g[3])**2)*(1+.18*math.sin(5*math.atan2(z-g[1],x-g[0])+g[0])) for g in glades)
pr_=prep(road);trp=prep(TR)
def light(x,z): # 0 closed forest .. 1 open: roads, glades, thin places
    d=RL.distance(Point(x,z));return max(0,min(1,max(1-abs(d-45)/50,1.6-glade(x,z)*.8 if glade(x,z)<2 else 0,-at(dens,x,z)*.55)))
def setback(x,z): return 5.5+max(0,5.5+7*at(edge,x,z))
KINDS=[ # name, scale range, spacing radius, tries, wanted, rule
 ('veteran',(1.12,1.38),19.5,16000,270,lambda x,z,l:at(age,x,z)>.35),
 ('mature',(.86,1.12),14.5,60000,1250,lambda x,z,l:at(age,x,z)>-.9),
 ('young',(.56,.84),10.2,60000,680,lambda x,z,l:random.random()<.25+.9*l or at(age,x,z)<-.5),
 ('sapling',(.32,.52),6.0,40000,330,lambda x,z,l:random.random()<.04+l*l*.8)]
T=[];cell={}
def ok(x,z,r):
    i,j=int(x//40),int(z//40)
    for a in(-1,0,1):
        for b in(-1,0,1):
            for q in cell.get((i+a,j+b),()):
                if math.hypot(q[0]-x,q[1]-z)<(q[2]+r)*(.86 if q[2]>r*1.5 else 1): return False
    return True
def add(x,z,s,r,kind,sp,lean,ld): T.append([x,z,sp,s,random.uniform(0,360),lean,ld,kind]);cell.setdefault((int(x//40),int(z//40)),[]).append((x,z,r))
def species(x,z,kind):
    k=at(dark,x,z)
    if kind in('veteran','mature') and k>1.55 and random.random()<.75: return 4 # a dark stand of cedars
    if random.random()<.035+(.05 if k>1.1 else 0): return 5 # single zelkova
    if x<520 and random.random()<max(0,(520-x)/900): return 6 # pines towards the beach
    return 1 if (kind=='sapling' or random.random()<.45) else 2 if random.random()<.5 else 3
def lean_to(x,z,kind): # leans a little towards the open side
    best=None
    for k in range(8):
        a=k*math.pi/4;l=light(x+32*math.cos(a),z+32*math.sin(a))+(.7 if pr_.contains(Point(x+32*math.cos(a),z+32*math.sin(a))) else 0);best=max(best or (l,a),(l,a))
    base=light(x,z);k=max(0,best[0]-base);return min(11,random.gammavariate(1.6,1.3)+k*random.uniform(2,8)),best[1]+random.gauss(0,.5) if k>.15 else random.uniform(0,6.28)
def valid(x,z,extra=0):
    p=Point(x,z);return X0F+20<x<X1F-15 and Z0F<z<Z1F-12 and not sand(x,z) and gy(x,z)>2.6 and RL.distance(p)>0 and road.distance(p)>setback(x,z)+extra and TR.distance(p)>2.5 and glade(x,z)>1
# --- the avenue: old trees on both sides of the highway, bent over it (owner's picture, 29 Dec). They follow the road, but nothing about them is regular
AX0,AX1,HZ=322,4392,3998
plots=unary_union([affinity.rotate(box(p['pos'][0]-p['size'][0]/2,p['pos'][2]-p['size'][2]/2,p['pos'][0]+p['size'][0]/2,p['pos'][2]+p['size'][2]/2),math.degrees(math.atan2(-p['look'][0],-p['look'][2]))*-1) for p in json.load(open(D+'markers.json'))['dealership_plots']])
side_=unary_union([l.buffer(w/2) for l,w,i in rdS if not i.startswith('sakura_coast')]);SP_=prep(side_.buffer(15));PLB=prep(plots.buffer(26));PL2=prep(plots.buffer(13))
avenue=[]
for sg in(-1,1):
    x=AX0+random.uniform(0,20)
    while x<AX1:
        z=HZ+sg*(40+random.uniform(8.5,15.5));s=random.triangular(1.75,2.5,2.15)
        if not SP_.contains(Point(x,z)) and not PLB.contains(Point(x,z)) and not sand(x,z):
            add(x,z,s,20.5*s/2.15,'avenue',random.choice([1,1,3,3,2]),random.uniform(6.5,13),-sg*math.pi/2+random.gauss(0,.38));avenue.append((x,z,s))
            if random.random()<.12: T.append([x+random.uniform(5,8),z+sg*random.uniform(1,5),random.choice([1,2,3]),s*random.uniform(.5,.7),random.uniform(0,360),random.uniform(6,12),-sg*math.pi/2+random.gauss(0,.6),'avenue'])
            x+=random.choice([random.uniform(27,36),random.uniform(32,44),random.uniform(32,44),random.uniform(42,58)])
        else: x+=6
print('avenue',len(avenue))
# round the turning circle a few big ones that reach over the edge
for k in range(9):
    a=math.pi+.75+k*(2*math.pi-1.5)/8+random.gauss(0,.09);q=CIRC[2]+random.uniform(9,17);x,z=CIRC[0]+q*math.cos(a),CIRC[1]+q*math.sin(a)
    if road.distance(Point(x,z))>7 and ok(x,z,14): add(x,z,random.uniform(1.25,1.75),17,'veteran',random.choice([1,2,3]),random.uniform(3,9),a+math.pi+random.gauss(0,.4))
# north of the highway: the same wood, thinning out towards the houses
def vnorth(x,z): p=Point(x,z);return AX0-10<x<AX1 and not SP_.contains(p) and not PL2.contains(p) and HZ-z>40+setback(x,z)+4
nn_=noise(150,21);n=0
for kind,(s0,s1),r,tries,want in (('veteran',(1.12,1.38),19.5,2500,34),('mature',(.86,1.12),14.5,6000,120),('young',(.56,.84),10.2,5000,60),('sapling',(.32,.52),6,3000,34)):
    m=0
    for _ in range(tries):
        if m>=want: break
        x,z=random.uniform(AX0,AX1),random.uniform(3850,3950);d=at(nn_,x,Z0F+(z-3850)*4)+.35-(3950-z)/62
        if random.random()>1/(1+math.exp(-d*4)) or not vnorth(x,z): continue
        s=random.uniform(s0,s1);rr=r*s/((s0+s1)/2)*random.uniform(.84,1.2)
        if not ok(x,z,rr): continue
        add(x,z,s,rr,kind,5 if random.random()<.05 else random.choice([1,2,3]),min(10,random.gammavariate(1.6,1.6)),random.uniform(0,6.28));m+=1;n+=1
print('north',n)
for kind,(s0,s1),r,tries,want,rule in KINDS:
    n=0
    for _ in range(tries):
        if n>=want: break
        x,z=random.uniform(X0F,X1F),random.uniform(Z0F,Z1F);d=at(dens,x,z)
        # logistic: thick groves, thin woods, holes; the wood fades out to the east end and the beach
        fade=min(1,(4620-x)/260 if x>4360 else 1,(x-60)/520 if x<580 else 1);pd=fade/(1+math.exp(-(d+.42)*5.2))
        if random.random()>pd or not valid(x,z,0 if kind!='veteran' else 5): continue
        l=light(x,z)
        if not rule(x,z,l): continue
        s=random.uniform(s0,s1);rr=r*s/((s0+s1)/2)*random.uniform(.84,1.25)*(.9 if d>.6 else 1.12 if d<-.2 else 1)
        if not ok(x,z,rr): continue
        sp=species(x,z,kind);le,ld=lean_to(x,z,kind)
        if sp in(4,5): le*=.25
        add(x,z,s,rr,kind,sp,le,ld);n+=1
        if sp<4 and kind in('mature','young') and random.random()<.13: # two or three trunks from one root
            for _ in range(random.choice([1,1,2])):
                a=random.uniform(0,6.28);q=random.uniform(3.2,6)*s;xx,zz=x+q*math.cos(a),z+q*math.sin(a)
                if valid(xx,zz): T.append([xx,zz,random.choice([1,2,3]),s*random.uniform(.6,.92),random.uniform(0,360),random.uniform(5,12),a,'twin'])
    print(kind,n)
C_=np.array([[t[0],t[1]] for t in T]);from scipy.spatial import cKDTree
kd=cKDTree(C_);nn=kd.query(C_,2)[0][:,1];print('trees',len(T),'nearest neighbour: 5%% %.0f median %.0f 95%% %.0f'%tuple(np.percentile(nn,[5,50,95])))
# tint patches, detail level
out=[]
for t in T:
    x,z=t[0],t[1];h=(.45+.6*at(hue,x,z)+random.gauss(0,.5)) if t[7]=='avenue' else at(hue,x,z)+random.gauss(0,.35);tint=1 if h<-.55 else 3 if h>.8 else 2;d=road.distance(Point(x,z));near_=int(t[7]=='avenue' or d<34 and t[7]!='sapling' and random.random()<.75)
    out.append([round(x,1),round(z,1),t[2],round(t[3],2),round(t[4]),round(t[5],1),round(math.degrees(t[6]))%360,tint,near_,int(d<120)])
# ground: petals under thick crowns and along the road edges, bare earth on the trails and round old trunks
pet=[]
crown=np.zeros((nz,nx),np.float32)
for t in T:
    if t[2]<4: cv2.circle(crown,(int((t[0]-X0F)/G),int((t[1]-Z0F)/G)),max(1,int(15*t[3]/G)),1,-1)
cover=cv2.GaussianBlur(crown,(0,0),1.6);pn=noise(60,11)*.5+noise(24,12)*.6;P=(cover*1.7+pn*.6>1.02)
for j in range(nz):
    for i in range(nx):
        x,z=X0F+i*G+4,Z0F+j*G+4
        if P[j,i] and (x>4660 or x<40 or gy(min(x,4740),z)<2.5 or sand(x,z) or sand(x+10,z-10) or road.distance(Point(x,z))<3): P[j,i]=False
rows=[]
for j in range(nz):
    r=[];i=0
    while i<nx:
        x,z=X0F+i*G+4,Z0F+j*G+4
        if P[j,i] and not sand(x,z) and road.distance(Point(x,z))>2:
            s=i
            while i<nx and P[j,i]: i+=1
            r+=[s,i-1]
        i+=1
    rows.append(r)
rocks=[]
for _ in range(4000):
    if len(rocks)>=70: break
    x,z=random.uniform(X0F,X1F),random.uniform(Z0F,Z1F)
    if valid(x,z) and at(dens,x,z)<.6 and at(edge,x,z)>.7:
        for _ in range(random.choice([1,2,2,3,4])): rocks.append([round(x+random.gauss(0,5),1),round(z+random.gauss(0,5),1),round(random.uniform(1.4,5),1)])
fall=[]
for q in out:
    if q[2]<4 and q[9] and q[3]>.75 and math.hypot(q[0]-CIRC[0],q[1]-CIRC[1])>60 and all(math.hypot(q[0]-f[0],q[1]-f[1])>75 for f in fall): fall.append([q[0],q[1],round(22*q[3])])
bench=[]
bush=[] # { x, z, kind 1 hedge 2 round 3 azalea, turn, size }: groups between the trunks, behind the chain
def bfree(x,z,m=3.2): p=Point(x,z);return road.distance(p)>m and not SP_.contains(p) and not PLB.contains(p) and not sand(x,z) and all(math.hypot(t[0]-x,t[1]-z)>3.6*t[3]+1 for t in T if abs(t[0]-x)<14)
for sg in(-1,1):
    x=AX0+15
    while x<AX1:
        z=HZ+sg*(40+random.uniform(5,7.5));c=random.random()
        if c<.4: # a piece of clipped hedge, one to three long
            for k in range(random.choice([1,2,2,3])):
                if bfree(x,z) and bfree(x+14,z): bush.append([round(x+8,1),round(z,1),1,0,round(random.uniform(.85,1.1),2)])
                x+=16
        else:
            for k in range(random.choice([1,2,3,3,4])):
                xx,zz=x+random.uniform(-9,9),z+sg*random.uniform(0,8)
                if bfree(xx,zz): bush.append([round(xx,1),round(zz,1),2 if c<.62 else 3,random.randrange(360),round(random.uniform(.75,1.35),2)])
        x+=random.uniform(26,75)
for k in range(26):
    a=random.uniform(0,6.28);q=CIRC[2]+random.uniform(5,16);x,z=CIRC[0]+q*math.cos(a),CIRC[1]+q*math.sin(a)
    if bfree(x,z,4): bush.append([round(x,1),round(z,1),random.choice([2,3,3]),random.randrange(360),round(random.uniform(.8,1.3),2)])
lamp=[] # { x, z, turn }: small lanterns behind the chain, now on one side, now on the other; front (-Z) to the road
for i,x in enumerate(np.arange(AX0+40,AX1,112)):
    sg=-1 if i%2 else 1
    for dx in(0,9,-9,18,-18,27):
        if bfree(x+dx,HZ+sg*45,3.5): lamp.append([round(float(x+dx),1),HZ+sg*45,0 if sg>0 else 180]);break
for k in range(6):
    a=math.radians(20+60*k);x,z=CIRC[0]+(CIRC[2]+5)*math.cos(a),CIRC[1]+(CIRC[2]+5)*math.sin(a)
    if bfree(x,z,3.5): lamp.append([round(x,1),round(z,1),round(math.degrees(math.atan2(x-CIRC[0],z-CIRC[1])))%360])
# the same clean look along the forest roads: hedges, azaleas and lanterns behind the chain, turned with the road
lines=[[x-5,HZ,x+5,HZ] for x in range(AX0,int(AX1)-12,30)]
ffree=lambda x,z,m=3.2:road.distance(Point(x,z))>m and not sand(x,z) and all(math.hypot(t[0]-x,t[1]-z)>3.6*t[3]+1 for t in T if abs(t[0]-x)<14)
FR=[(l,w,i) for l,w,i in rdS if i in('sf_1','sf_2','beach_rd')]
for l,w,i in FR:
    O=[(m,v) for m,v,j in rdS if j!=i];q=lambda t:np.array(l.interpolate(t).coords[0])
    clear=lambda p,m:p[1]>HZ+44 and math.hypot(p[0]-CIRC[0],p[1]-CIRC[1])>CIRC[2]+m and all(o.distance(Point(p))>v/2+m for o,v in O)
    for t in np.arange(20,l.length-20,30):
        a,b=q(t-5),q(t+5)
        if clear(a,3) and clear(b,3): lines.append([round(float(c),1) for c in (*a,*b)])
    if i=='beach_rd': continue
    for sg in(-1,1):
        t=30.
        while t<l.length-30:
            d=q(t+4)-q(t-4);d/=np.hypot(*d);nr=np.array([-d[1],d[0]])*sg;yaw=round(math.degrees(math.atan2(-d[1],d[0])))%360;c=random.random();base=q(t)+nr*(w/2)
            if c<.42:
                for k in range(random.choice([1,1,2])):
                    p=base+nr*random.uniform(4.6,6)+d*16*k*.98
                    if clear(p,12) and ffree(*p,3.4) and ffree(*(p+d*7),3) and ffree(*(p-d*7),3): bush.append([round(float(p[0]),1),round(float(p[1]),1),1,yaw,round(random.uniform(.85,1.05),2)])
            else:
                for k in range(random.choice([1,2,3])):
                    p=base+nr*random.uniform(5,11)+d*random.uniform(-9,9)
                    if clear(p,8) and ffree(*p): bush.append([round(float(p[0]),1),round(float(p[1]),1),2 if c<.62 else 3,random.randrange(360),round(random.uniform(.75,1.3),2)])
            t+=random.uniform(34,105)
    for n_,t in enumerate(np.arange(60,l.length-60,118)):
        sg=1 if n_%2 else -1
        for dt in(0,9,-9,18,-18,27):
            d=q(t+dt+4)-q(t+dt-4);d/=np.hypot(*d);nr=np.array([-d[1],d[0]])*sg;p=q(t+dt)+nr*(w/2+4.6)
            if clear(p,8) and ffree(*p,3.5): lamp.append([round(float(p[0]),1),round(float(p[1]),1),round(math.degrees(math.atan2(nr[0],nr[1])))%360,int(n_%4<2)]);break
print('lines',len(lines),'bushes',Counter_([b[2] for b in bush]),'lamps',len(lamp))
for g in glades[:2]: bench.append([round(g[0]+g[2]*.55,1),round(g[1]-g[3]*.2,1),round(random.uniform(200,250))])
d=dict(trees=out,grid=[X0F,Z0F,G],petals=rows,trails=[[[round(p.x,1),round(p.y,1)] for p in [t.interpolate(k) for k in np.arange(0,t.length,7)]] for t in trails],rocks=rocks,fall=fall,bench=bench,bush=bush,lamp=lamp,lines=lines,circle=list(CIRC),avenue=[AX0-20,AX1+10,HZ,40])
s=json.dumps(d,default=float,separators=(',',':'));open(D+'hanamori_forest.json','w').write(s)
from collections import Counter
print('json',len(s),'species',Counter(o[2] for o in out),'tint',Counter(o[7] for o in out),'near',sum(o[8] for o in out),'first rows',sum(o[9] for o in out),'petal cells',int(P.sum()),'rocks',len(rocks),'emitters',len(fall))
tri=lambda x,z,r:sum((5500 if o[8] and math.hypot(o[0]-x,o[1]-z)<260 else 1220) for o in out if math.hypot(o[0]-x,o[1]-z)<(1500 if o[3]>1.45 else 1000 if o[9] else 600))
print('triangles seen at most (all directions)',[round(tri(q,near(q).y,0)/1e6,2) for q in(760,1330,1900)],'highway',round(tri(1300,3998,0)/1e6,2))
pickle.dump(dict(T=T,out=out,trails=trails,glades=glades,road=road,P=P,bush=bush,lamp=lamp,lines=lines,circ=CIRC,fall=fall),open('forest.pkl','wb'))

# Step 2 of the lake: turns the plan (lake.pkl) into Data/lake_forest.json for BuildLakeForest.luau
import pickle,json,math,random,sys;sys.path.insert(0,'/home/claude/kita')
from kbase import *
random.seed(9);np.random.seed(9)
F=pickle.load(open('lake.pkl','rb'));TR=pickle.load(open('terrain.pkl','rb'));TS=TR['s'];R1=lambda v:round(float(v),1)
def sd(x,z):
    i,j=int((x-TR['X0'])/4),int((z-TR['Z0'])/4);return float(TS[j,i]) if 0<=i<TS.shape[1] and 0<=j<TS.shape[0] else 999
ST=[(l,w,i) for l,w,i,m in F['rd'] if i in F['STREET'] or i=='lake_loop_br1'];AX=box(-4700,-3180,-1790,-740);ST=[(l.intersection(AX),w,i) for l,w,i in ST]
rl=unary_union([l.buffer(w/2,cap_style=2) for l,w,i in ST]+[Point(c[0],c[1]).buffer(c[2]) for c in F['CIRC']]);allr=F['road']
KEEP=[t for t in F['T'] if not(t[2] in(1,2,3,4,5,6,7) and any(math.hypot(t[0]-c[0],t[1]-c[1])<c[2]+7 for c in F['CIRC']))]
trees=[]
for t,tn in zip(F['T'],F['tint']):
    if t not in KEEP: continue
    x,z,k,s,turn,lean,to,kind=t;d=rl.distance(Point(x,z));q=sd(x,z)
    if k==7: turn=180-math.degrees(to)+random.gauss(0,14);lean=0   # its own shape leans; Blender +X is -X in Roblox
    near=int(k not in(4,5) and (kind in('avenue','shore','old') or (d<30 and kind!='sapling' and random.random()<.6)));first=int(near or d<75 or 0<q<60)
    if k==6 and not first and random.random()<.7: k=random.choice([1,2,3]) # deep in the wood the lighter older model
    trees.append([R1(x),R1(z),k,round(s,2),int(turn)%360,R1(lean),int(math.degrees(to))%360,tn,near,first])
def lim(o): return 1800 if o[2]==8 else 1300 if o[3]>1.4 and o[9] else 900 if o[9] else 320 if o[3]<.55 else 520
FULL={1:5600,2:5600,3:5600,6:7270,7:6504,8:11804};LOD={1:1200,2:1200,3:1200,4:1450,5:1200,6:1616,7:1474,8:2364}
A=np.array([[o[0],o[1],lim(o),FULL.get(o[2],0) if o[8] else 0,LOD[o[2]],210+45*o[3]] for o in trees])
worst=[]
for x in range(-4300,-1850,150):
    for z in range(-3000,-800,150):
        d=np.hypot(A[:,0]-x,A[:,1]-z);v=d<A[:,2];n=(d<A[:,5])&(A[:,3]>0);worst.append((int((np.where(n,A[:,3],A[:,4])*v).sum()),int(v.sum()),x,z))
worst.sort(reverse=True);print('triangles all round, worst places',worst[:3],'median',worst[len(worst)//2][:2])
# middle lines, hedges and lanterns along the streets
lines=[];bush=[];lamp=[];fall=[]
other=lambda i:unary_union([l.buffer(w/2) for l,w,j,m in F['rd'] if j!=i and m!='tunnel'])
def free(x,z,m=3.2): p=Point(x,z);return allr.distance(p)>m and sd(x,z)>8 and all(math.hypot(t[0]-x,t[1]-z)>3.6*t[3]+1 for t in trees if abs(t[0]-x)<14) and not(-3260<x<-3085 and -1370<z<-1165) and not(abs(x+2672)<75 and -1790<z<-1690)
for l,w,i in ST:
    for g in getattr(l,'geoms',[l]):
        if g.length<60: continue
        O=prep(other(i).buffer(4));q=lambda t:np.array(g.interpolate(min(max(t,0),g.length)).coords[0]);cir=lambda p,m:all(math.hypot(p[0]-c[0],p[1]-c[1])>c[2]+m for c in F['CIRC'])
        for t in np.arange(20,g.length-20,30):
            a,b=q(t-5),q(t+5)
            if cir(a,4) and not O.contains(Point(a)) and not O.contains(Point(b)): lines.append([R1(v) for v in(*a,*b)])
        big=i.startswith('lake_l')
        for sg in(-1,1):
            t=random.uniform(20,60)
            while t<g.length-25:
                d=q(t+4)-q(t-4);d/=np.hypot(*d);nr=np.array([-d[1],d[0]])*sg;base=q(t)+nr*(w/2);yaw=round(math.degrees(math.atan2(-d[1],d[0])))%360;c=random.random()
                if c<.34: P=[(base+nr*random.uniform(4.6,6)+d*15.7*k,1,yaw,random.uniform(.85,1.05)) for k in range(random.choice([1,1,2]))]
                else: P=[(base+nr*random.uniform(5,12)+d*random.uniform(-9,9),2 if c<.55 else 3,random.randrange(360),random.uniform(.75,1.3)) for k in range(random.choice([1,2,3]))]
                for p,k,y,s in P:
                    if cir(p,5) and free(*p) and (k>1 or free(*(p+d*7),3) and free(*(p-d*7),3)): bush.append([R1(p[0]),R1(p[1]),k,y,round(s,2)])
                t+=random.uniform(60,150) if big else random.uniform(110,260)
        for n,t in enumerate(np.arange(60,g.length-40,125 if big else 190)):
            sg=1 if n%2 else -1
            for dt in(0,9,-9,18,-18,27):
                d=q(t+dt+4)-q(t+dt-4);d/=np.hypot(*d);nr=np.array([-d[1],d[0]])*sg;p=q(t+dt)+nr*(w/2+4.6)
                if cir(p,5) and free(*p,3.5): lamp.append([R1(p[0]),R1(p[1]),round(math.degrees(math.atan2(nr[0],nr[1])))%360,int(n%4<2)]);break
for k,c in enumerate(F['CIRC']):
    for j in range(4):
        a=math.radians(45+90*j);x,z=c[0]+(c[2]+5)*math.cos(a),c[1]+(c[2]+5)*math.sin(a)
        if free(x,z,3.5): lamp.append([R1(x),R1(z),round(math.degrees(math.atan2(x-c[0],z-c[1])))%360,j%2])
for t in trees:
    if t[2] not in(4,5) and t[9] and t[3]>.8 and all(math.hypot(t[0]-f[0],t[1]-f[1])>95 for f in fall): fall.append([t[0],t[1],round(24*min(t[3],1.5))])
K={'rock':1,'reed':2,'lily':3};shore=[[K[a],b,R1(x),R1(z),round(s,2),random.randrange(360)] for a,b,x,z,s in F['SH']]
rk=[];
for _ in range(400): # single boulders in the wood
    x,z=random.uniform(-4300,-1850),random.uniform(-3080,-800)
    if len(rk)<46 and sd(x,z)>30 and allr.distance(Point(x,z))>14 and free(x,z,14): rk.append([1,random.choice([1,2,2,3]),R1(x),R1(z),round(random.uniform(.6,1.5),2),random.randrange(360)])
P0={i:[q for q in R if q['id']==i][0]['points'] for i in('hz_s1','hz_w3')}
def back(P,first):
    a=np.array(P[0 if first else -1],float)[[0,2]];b=np.array(P[5 if first else -6],float)[[0,2]];v=(b-a)/np.hypot(*(b-a));return [round(float(v[0]),4),round(float(v[1]),4)]
circles=[dict(road='hz_s1',x=-2375.0,z=-1187.5,outer=66,island=24,kind='lantern',back=back(P0['hz_s1'],False)),dict(road='hz_w3',x=-3997.9,z=-3071.7,outer=62,island=22,kind='pine',back=back(P0['hz_w3'],True))]
D_=dict(trees=trees,shore=shore+rk,bush=bush,lamp=lamp,lines=lines,fall=fall,circles=circles,roads=[i for l,w,i in ST],box=[-4700,-3180,-1790,-740],level=TR['WL'])
s=json.dumps(D_,separators=(',',':'));open(D+'lake_forest.json','w').write(s)
from collections import Counter
print('trees',len(trees),Counter(t[2] for t in trees),'near',sum(t[8] for t in trees),'first rows',sum(t[9] for t in trees),'shore',Counter(q[0] for q in shore),'boulders',len(rk),'bushes',len(bush),'lamps',len(lamp),'lit',sum(q[3] for q in lamp),'lines',len(lines),'petal sources',len(fall),'circles',circles,'characters',len(s))

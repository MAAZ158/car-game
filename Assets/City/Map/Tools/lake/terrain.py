# Lake Sakuya, the ground: the oval lake becomes a natural one by noise displacement; brooks by fractal branching. Writes terrain.pkl (cells of 4)
import sys,pickle,random;sys.path.insert(0,'/home/claude/kita')
from kbase import *
from scipy.ndimage import distance_transform_edt as edt,gaussian_filter as gf,map_coordinates
random.seed(5);G=4;X0,Z0,X1,Z1=-3560,-2960,-1820,-1600;nx,nz=(X1-X0)//G+1,(Z1-Z0)//G+1;WL=44.6
xs=X0+G*np.arange(nx);zs=Z0+G*np.arange(nz);XX,ZZ=np.meshgrid(xs,zs)
H0=np.array([[gy(x,z) for x in xs] for z in zs],float)
def noise(sc,seed):
    r=np.random.RandomState(seed);n=gf(r.randn(nz+160,nx+160),sc/G/2.2)[80:80+nz,80:80+nx];return (n-n.mean())/n.std()
def fbm(sc,seed,oct=5,gain=.5): return sum(noise(sc/2**o,seed+o)*gain**o for o in range(oct))/sum(gain**(2*o) for o in range(oct))**.5
cm=cv2.imread(D+'colormap.png').astype(int);C0=np.array([[cm[int((z+4750)/4),int((x+4750)/4)] for x in xs] for z in zs]);W0=C0[...,0]>C0[...,2]+30
river=W0&((XX-(-2672))**2/560**2+(ZZ+2262)**2/365**2>1);river&=XX<-3080
lake=W0&~river
sd=edt(~lake)*G-edt(lake)*G # distance to the old oval shore, land positive
# 1. domain warp: the point where the distance is read is itself moved by noise, so bays bend and headlands hook
wx,wz=fbm(330,11,4)*62,fbm(330,31,4)*58
s=map_coordinates(sd,[np.clip((ZZ+wz-Z0)/G,0,nz-1),np.clip((XX+wx-X0)/G,0,nx-1)],order=1)
# 2. displacement in five octaves: big bays, small coves, a ragged edge
s=s+fbm(300,51,5,.55)*40
road=unary_union([LineString([(p[0],p[-1]) for p in r['points']]).buffer(r['width']/2) for r in R if r['id'] in('lake_loop','lake_loop_2','lake_loop_br1','lake_link')])
rm=np.zeros((nz,nx),np.uint8)
for q in getattr(road,'geoms',[road]): cv2.fillPoly(rm,[np.round((np.array(c.coords)-[X0,Z0])/G).astype(np.int32) for c in [q.exterior]+list(q.interiors)],1)
DR=edt(rm==0)*G;s=np.maximum(s,64-DR) # never nearer than 70 to the road
# the lawn in the south stays wide: the shore keeps back there
s=np.maximum(s,np.where((np.abs(XX+2660)<330)&(ZZ>-1960),(ZZ+1935)*1.1+fbm(120,71,4)*9,-1e9))
# 3. islands: the same noise round points in the water
def isle(x,z,r,seed): return np.hypot(XX-x,ZZ-z)-r*(1+.24*fbm(max(44,r*1.5),seed,4)) # distance to its shore, land negative
ISL=[(-2862,-2040,74,81),(-2300,-2330,30,91),(-2262,-2286,17,95),(-3020,-2380,22,99)]
isl=np.minimum.reduce([isle(*i) for i in ISL]);s=np.maximum(s,-isl)
# the river flows in
ml=np.ones((nz,nx),np.uint8);cv2.polylines(ml,[np.round((np.array([(-3150,-2546),(-3095,-2494),(-3050,-2452),(-2990,-2412)])-[X0,Z0])/G).astype(np.int32)],False,0,1);s=np.minimum(s,edt(ml)*G-30-fbm(80,171,3)*4)
# keep one body of water
m=(s<0).astype(np.uint8);n,l=cv2.connectedComponents(m);k=np.argmax([ (l==i).sum() if i else 0 for i in range(n)]);s=np.where((s<0)&(l!=k),4,s)
s=np.where(s<0,-edt(s<0)*G,edt(s>=0)*G)+gf(np.random.RandomState(3).randn(nz,nx),1.2)*3
# 4. heights: bank steep or flat by noise, terraces of rock on the steep ones; the bed falls away unevenly
st=np.clip(.5+.42*fbm(260,131,3),.10,1) # 0 flat beach .. 1 steep
land_=WL+.5+np.where(s>0,s*(.10+.55*st)+np.maximum(0,s-14)**1.25*.10,0)
step=5.;ter=np.floor(land_/step)*step+step*np.clip((land_/step-np.floor(land_/step)-.55)/.45,0,1)**.7;land_=np.where(st>.62,land_*.45+ter*.55,land_)
land_+=fbm(60,141,4)*.8*np.clip(s/20,0,1)
bed=WL-.4-(-s).clip(0)**.8*(.16+.35*st)-np.clip(fbm(170,151,4),-1,2)*2.2*np.clip(-s/60,0,1);bed=np.maximum(bed,WL-24)
ok_=(sd>34)&~river;w0=ok_.astype(float);base=H0*0;ww=H0*0
for sg in(4,10,24,60): a,b=gf(H0*w0,sg),gf(w0,sg);base=np.where((ww<.05)&(b>1e-3),a/np.maximum(b,1e-9),base);ww=np.maximum(ww,b)
base=np.where(ok_,H0,gf(base,2.5)) # the ground as if the old rim had never been there
near=np.where(isl<14,WL+1.2+np.clip(-isl,0,40)*.13+fbm(70,161,3)*.5,1e9)
new=np.where(s>0,np.minimum(np.minimum(base,land_),near),bed)
k=np.clip((s-55)/60,0,1);k=k*k*(3-2*k);k=np.where(DR<34,1,k)
H=np.where(s>0,new*(1-k)+base*k,new);H=np.where(river,H0,H);H=np.where((s>0)&~river&(DR>8)&(sd<90),gf(H,1.6)*.75+H*.25,H);H=np.where(s>0,np.maximum(H,np.where(river,H,WL+.35)),H)
# 5. brooks: grown uphill from the shore, forking like a tree (order 0 = mouth); each fork thinner. They start at culverts under the lake road
brooks=[]
def at(A,x,z): return float(A[min(max(int(round((z-Z0)/G)),0),nz-1),min(max(int(round((x-X0)/G)),0),nx-1)])
def grow(x,z,a,L,w,o):
    P=[(x,z)];n=int(L/9);side=random.choice([-1,1])
    for i in range(n):
        g=8;up=math.atan2(at(H,x,z+g)-at(H,x,z-g),at(H,x+g,z)-at(H,x-g,z));da=(up-a+math.pi)%(2*math.pi)-math.pi;a+=max(-.35,min(.35,da*.14))+.38*math.sin(i*.75+side)*.55+random.gauss(0,.13);nx_,nz_=x+9*math.cos(a),z+9*math.sin(a)
        if at(DR,nx_,nz_)<5 or at(s,nx_,nz_)<-3 and i>2: break
        x,z=nx_,nz_;P.append((x,z))
    if len(P)>2:
        brooks.append((P,w,o))
        if o<3 and at(DR,x,z)>12:
            for sg in(-1,1): grow(x,z,a+sg*random.uniform(.35,.7),L*random.uniform(.55,.8),w*(.72 if sg==1 else .6),o+1)
for x,z in((-2480,-2640),(-2050,-2080),(-3265,-2050)): # mouths: nearest shore cell
    j,i=np.unravel_index(np.argmin(np.where((s>0)&(s<7)&(isl>20),np.hypot(XX-x,ZZ-z),1e9)),s.shape);gz_,gx_=np.gradient(gf(s,3));grow(xs[i],zs[j],math.atan2(gz_[j,i],gx_[j,i]),95,8.5,0)
BR=np.full((nz,nx),1e9)
for P,w,o in brooks:
    im=np.ones((nz,nx),np.uint8);cv2.polylines(im,[np.round((np.array(P)-[X0,Z0])/G*16).astype(np.int32)],False,0,1,cv2.LINE_8,4);BR=np.minimum(BR,edt(im)*G-w/2)
H=np.where((s>0)&(BR<16),np.minimum(H,H-3.2*np.clip(1-BR/9,0,1)),H)
print('shore length old',round(sum(cv2.arcLength(c,True) for c in cv2.findContours(lake.astype(np.uint8),0,1)[0])*G),'new',round(sum(cv2.arcLength(c,True) for c in cv2.findContours((s<0).astype(np.uint8),1,1)[0])*G),'brook pieces',len(brooks),'least distance to road',DR[s<0].min(),'H',H.min(),H.max())
pickle.dump(dict(G=G,X0=X0,Z0=Z0,H=H,H0=H0,s=s,isl=isl,river=river,DR=DR,BR=BR,brooks=brooks,WL=WL,ISL=ISL,st=st),open('terrain.pkl','wb'))
v=np.zeros((nz,nx,3),np.uint8);g=np.gradient(H);sh=np.clip(1+(g[0]+g[1])*.12,.45,1.5);v[:]=np.clip(np.array((92,140,112))*sh[...,None],0,255);d=np.clip((WL-H)/18,0,1)[...,None];w_=(s<0)|river;v[w_]=(np.array((190,170,120))*(1-d)+np.array((120,84,40))*d)[w_];v[(BR<0)&(s>0)]=(200,170,120);v[rm>0]=(140,170,200)
cv2.imwrite('/tmp/ter.jpg',cv2.resize(v,None,fx=3.4,fy=3.4,interpolation=cv2.INTER_LINEAR))

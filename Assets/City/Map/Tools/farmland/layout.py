# The farmland: smooth rolling ground between the roads, dirt tracks, farmsteads, and where corn grows (cells of 5.4, blocks of 8 x 8 cells)
import sys;sys.path.insert(0,'/home/claude/kita');sys.argv=['x']
from kbase import *
from shapely.geometry import box,LineString,Point,Polygon
from shapely.ops import unary_union
from shapely.prepared import prep
from shapely import contains_xy
from scipy.ndimage import distance_transform_edt,map_coordinates
import pickle
C=5.4;B=8*C;X0,Z0=-4406.4,-129.6;NBX,NBZ=52,62          # blocks
NX,NZ=NBX*8,NBZ*8;X1,Z1=X0+NX*C,Z0+NZ*C;print('area',X0,Z0,X1,Z1)
RL=[(r['id'],LineString([(p[0],p[-1]) for p in r['points']]),r['width'],np.array([[p[0],p[1],p[-1]] for p in r['points']],float)) for r in R if len(r['points'])>1]
near=[q for q in RL if q[1].intersects(box(X0-150,Z0-150,X1+150,Z1+150)) and q[0]!='ginmon_ug']
ROAD=unary_union([l.buffer(w/2,cap_style='round') for i,l,w,p in near])
mk=json.load(open(D+'markers.json'));PL=[]
for d in mk['dealership_plots']:
    x,y,z=d['pos'];
    if X0-100<x<X1+100 and Z0-100<z<Z1+100: PL.append((d['id'],x,y,z,d['look']))
def rot(x,z,hw,hd,look): 
    a=math.atan2(look[0],look[2]);return affinity.translate(affinity.rotate(box(-hw,-hd,hw,hd),-math.degrees(a)),x,z)
PLOT=unary_union([rot(x,z,58,63,l) for _,x,y,z,l in PL])
tk=json.load(open(D+'tekko.json'));TK=unary_union([Point(q[2],q[3]).buffer(60) for q in tk['items'] if len(q)>3 and isinstance(q[1],str)])
TK=unary_union([TK,box(-4800,2585,-2000,2900)])
ng=json.load(open(D+'nishi_ground.json'));NI=unary_union([box(*q).buffer(12) for q in ng['regions']])
HOME=unary_union([box(-4400,-600,-2000,-120),box(-3160,-400,-2100,20)])
TUN=box(-3170,1866,-2100,2014)
# farmsteads { x, z, half sizes } and hills with a lone tree or a wind pump
YARD={'home':(-4070,806,62,50),'barn':(-3470,820,46,40),'bins':(-3462,1452,44,34),'ruin':(-2500,300,34,30),'field':(-4090,1460,30,24)}
TR={ # dirt tracks, each from road to road
 't1':[(-4246,1096),(-4215,1010),(-4170,930),(-4150,850),(-4070,806)],
 't2':[(-4070,806),(-3985,770),(-3900,690),(-3860,600),(-3880,500)],
 't3':[(-3738,905),(-3660,930),(-3560,890),(-3470,820),(-3370,770),(-3290,800),(-3128,760)],
 't4':[(-3470,820),(-3480,720),(-3430,630),(-3420,520)],
 't5':[(-4420,1420),(-4330,1400),(-4210,1440),(-4090,1460),(-3960,1420),(-3840,1470),(-3712,1440)],
 't6':[(-4090,1460),(-4120,1570),(-4060,1680),(-4080,1800)],
 't7':[(-3712,1500),(-3600,1470),(-3462,1452),(-3330,1500),(-3205,1470)],
 't8':[(-3462,1452),(-3440,1340),(-3480,1230),(-3440,1115)],
 't9':[(-4050,-172),(-4080,-60),(-4010,80),(-4060,220),(-3990,360),(-4010,494)],
 't10':[(-3138,250),(-3040,230),(-2960,300),(-2815,290)],
 't11':[(-2817,330),(-2700,360),(-2600,310),(-2500,300),(-2380,260),(-2290,300),(-2143,280)],
 't12':[(-2500,300),(-2480,400),(-2520,533)],
 't13':[(-3120,860),(-3020,820),(-2930,860),(-2818,820)],
 't14':[(-2815,930),(-2700,900),(-2590,820),(-2450,840),(-2330,780),(-2143,800)],
 't15':[(-2580,533),(-2560,650),(-2590,820),(-2560,940),(-2580,1040)],
 't16':[(-4460,2160),(-4330,2200),(-4200,2130),(-4050,2180),(-3920,2120),(-3704,2080)],
 't17':[(-3704,2010),(-3600,2040),(-3460,2000),(-3340,2060),(-3150,2040)],
 't18':[(-3450,1778),(-3480,1890),(-3460,2000),(-3500,2130),(-3440,2260),(-3470,2400),(-3440,2618)],
 't19':[(-3205,1560),(-3060,1540),(-2940,1600),(-2802,1560)],
 't20':[(-3120,2230),(-2980,2200),(-2850,2270),(-2700,2210),(-2560,2260),(-2460,2200)],
 't21':[(-2700,2210),(-2680,2330),(-2730,2450),(-2700,2618)],
 't22':[(-2790,1400),(-2680,1370),(-2560,1420),(-2420,1380)],
}
def smooth(p,n=6):
    p=np.array(p,float);q=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]);o=[]
    for i in range(1,len(q)-2):
        for t in np.linspace(0,1,n*2,endpoint=False): o.append(.5*(2*q[i]+(q[i+1]-q[i-1])*t+(2*q[i-1]-5*q[i]+4*q[i+1]-q[i+2])*t*t+(3*q[i]-q[i-1]-3*q[i+1]+q[i+2])*t**3))
    return o+[p[-1]]
TL={k:LineString(smooth(v)) for k,v in TR.items()}
YD=unary_union([affinity.scale(Point(x,z).buffer(1),hw*1.12,hd*1.12) for x,z,hw,hd in YARD.values()])
TRK=unary_union([l.buffer(9.5,cap_style='flat') for l in TL.values()]+[YD])
NO=unary_union([ROAD.buffer(9),PLOT.buffer(6),TK,NI,HOME,TUN])
# ground on a grid of 10.8: harmonic between the roads' heights and the old ground outside, then hills
G=10.8;gx=X0+G*np.arange(NX//2+1);gz=Z0+G*np.arange(NZ//2+1);XX,ZZ=np.meshgrid(gx,gz)
base=np.array([[gy(x,z) for x in gx] for z in gz]);fixed=contains_xy(unary_union([ROAD,PLOT,TK,NI,HOME]),XX,ZZ)
V=np.vstack([np.column_stack([np.interp(np.linspace(0,1,int(l.length//4)+2),np.r_[0,np.cumsum(np.hypot(np.diff(p[:,0]),np.diff(p[:,2])))]/np.hypot(np.diff(p[:,0]),np.diff(p[:,2])).sum(),p[:,k]) for k in range(3)]) for i,l,w,p in near])
from scipy.spatial import cKDTree
kd=cKDTree(V[:,[0,2]]);RI=contains_xy(ROAD,XX,ZZ);dd,ii=kd.query(np.c_[XX[RI],ZZ[RI]]);h=base.copy();h[RI]=V[ii,1]
edge=np.zeros_like(fixed);edge[[0,-1]]=edge[:,[0,-1]]=True;fix=fixed|edge;f0=h.copy()
for _ in range(9000):
    h[1:-1,1:-1]=.25*(h[2:,1:-1]+h[:-2,1:-1]+h[1:-1,2:]+h[1:-1,:-2]);h[fix]=f0[fix]
tun=contains_xy(TUN.buffer(12),XX,ZZ);h[tun]=base[tun]
free=~(fixed|contains_xy(NO,XX,ZZ));dist=distance_transform_edt(np.pad(free,1))[1:-1,1:-1]*G
rng=np.random.default_rng(11)
def noise(l,s): 
    n=np.random.default_rng(s).normal(size=h.shape);n=gaussian_filter(n,l/G);return n/n.std()
rel=7.2*noise(125,3)+2.0*noise(52,4)+.45*noise(22,5);rel=3+14*np.tanh(rel/14)
ds=gaussian_filter(np.minimum(dist,190),2.2)*np.clip(dist/45,0,1);m=np.clip((ds-14)/165,0,1);m=m*m*(3-2*m)*1.15
for x,z,hw,hd in YARD.values():                                   # a farm stands level
    e=np.hypot(np.maximum(abs(XX-x)-hw,0),np.maximum(abs(ZZ-z)-hd,0));k=np.clip(1-e/70,0,1);k=k*k*(3-2*k);i,j=int((z-Z0)/G),int((x-X0)/G);rel=rel*(1-k)+rel[i,j]*k
T=h+rel*m;
for x,z,hw,hd in YARD.values():
    e=np.hypot(np.maximum(abs(XX-x)-hw,0),np.maximum(abs(ZZ-z)-hd,0));k=np.clip(1-e/60,0,1);k=k*k*(3-2*k);i,j=int((z-Z0)/G),int((x-X0)/G);T=T*(1-k)+T[i,j]*k
T=np.where(free,gaussian_filter(T,.7)*np.clip(dist/40,0,1)+T*(1-np.clip(dist/40,0,1)),T)
sx,sz=np.gradient(T,G);S=np.hypot(sx,sz);print('steepest in the fields %.2f'%S[free&(dist>12)].max(),'relief',(rel*m)[free].min().round(1),(rel*m)[free].max().round(1))
# corn
cx=X0+C*(np.arange(NX)+.5);cz=Z0+C*(np.arange(NZ)+.5);CX,CZ=np.meshgrid(cx,cz)
corn=~contains_xy(unary_union([NO.buffer(2.7),TRK.buffer(3)]),CX,CZ)
# ragged edges and a few thin places
nz=gaussian_filter(rng.normal(size=corn.shape),1.1);nz/=nz.std();d2=distance_transform_edt(corn);corn&=~((d2<2)&(nz>1.0))
big=gaussian_filter(rng.normal(size=corn.shape),9);big/=big.std();corn&=~((big>2.15)&(nz>-.6))
# no slivers
from scipy.ndimage import label
lb,n=label(corn);cnt=np.bincount(lb.ravel());corn&=cnt[lb]>150
# which way the rows run: by field (between the roads)
fl,n=label(~contains_xy(ROAD,CX,CZ));way=np.random.default_rng(6).integers(0,2,n+1)[fl]
print('corn cells',corn.sum(),'stalks',corn.sum()*8,'blocks',sum(corn[j*8:j*8+8,i*8:i*8+8].any() for i in range(NBX) for j in range(NBZ)),'full',sum(corn[j*8:j*8+8,i*8:i*8+8].all() for i in range(NBX) for j in range(NBZ)),'track',round(sum(l.length for l in TL.values())))
pickle.dump(dict(T=T,corn=corn,way=way,free=free,dist=dist,TL=TL,YARD=YARD,ROAD=ROAD,NO=NO,PLOT=PLOT,TRK=TRK,gx=gx,gz=gz,X0=X0,Z0=Z0,C=C,NBX=NBX,NBZ=NBZ,base=base,PL=PL,big=big),open('layout.pkl','wb'))
s=.55;W,HH=int((X1-X0+300)*s),int((Z1-Z0+300)*s);Q=lambda x,z:(int((x-X0+150)*s),int((z-Z0+150)*s))
im=np.zeros((HH,W,3),np.uint8);im[:]=(66,92,92)
Tb=cv2.resize(T,(int((X1-X0)*s),int((Z1-Z0)*s)),interpolation=cv2.INTER_CUBIC);a,b=np.gradient(Tb,1/s);sh=(1/np.sqrt(1+(6*a)**2+(6*b)**2)*(1+3.2*b+1.6*a)).clip(.45,1.5)
cm=cv2.resize(corn.astype(np.uint8),(Tb.shape[1],Tb.shape[0]),interpolation=cv2.INTER_NEAREST);col=np.zeros(Tb.shape+(3,));col[:]=(74,112,124);col[cm>0]=(58,148,178);y,x=Q(X0,Z0)[1],Q(X0,Z0)[0];im[y:y+Tb.shape[0],x:x+Tb.shape[1]]=(col*sh[...,None]).clip(0,255)
def poly(g,c): 
    for p in getattr(g,'geoms',[g]):
        if p.geom_type=='Polygon': cv2.fillPoly(im,[np.array([Q(*v) for v in p.exterior.coords])]+[np.array([Q(*v) for v in r.coords]) for r in p.interiors],c)
poly(TRK,(118,160,192));poly(PLOT,(120,90,170));poly(ROAD,(190,190,190))
for k,(x,z,hw,hd) in YARD.items(): cv2.putText(im,k,Q(x-30,z),0,.6,(0,0,120),2)
for d in PL: cv2.putText(im,d[0],Q(d[1]-20,d[3]),0,.5,(255,255,255),1)
for g in range(-4400,-2100,200): cv2.putText(im,str(g),(Q(g,0)[0],12),0,.4,(255,255,255),1)
for g in range(0,2600,200): cv2.putText(im,str(g),(0,Q(0,g)[1]),0,.4,(255,255,255),1)
cv2.imwrite('layout.png',im)

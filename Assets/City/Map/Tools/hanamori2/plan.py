# Hanamori II: sakura hillside with a hairpin road, cascade, stone stairs, lookout. Plan: road, places, grown trees -> plan.pkl, picture
import sys,pickle;sys.path.insert(0,'/home/claude/kita')
from kbase import *
from scipy.ndimage import gaussian_filter1d,gaussian_filter,map_coordinates
rng=random.Random(12);g=lambda x,z:float(gy(min(4744,x),z))
gl={r['id']:r for r in R};ln=lambda i:LineString([(a[0],a[-1]) for a in gl[i]['points']])
ST=['east_hwy_n','hakuren_rd','kirigaoka_e','hanamori_rd','ic3_n','h2_1','h2_2','kgc_kirigaoka_e','kgc_hanamori_rd','kgc_h2_2','kgc_hakuren_link']
ROAD=unary_union([ln(i).buffer(gl[i]['width']/2) for i in ST])
W=44
way=[(3973,-2196),(4040,-2200),(4180,-2196),(4286,-2184),(4356,-2146),(4368,-2090),(4330,-2042),(4240,-2026),(4130,-2012),(4060,-1976),(4048,-1922),(4090,-1880),(4200,-1866),(4294,-1850),(4344,-1812),(4346,-1757),(4300,-1716),(4200,-1704),(4110,-1692),(4048,-1655),(4040,-1600),(4082,-1560),(4180,-1548),(4258,-1537),(4304,-1502),(4298,-1452),(4250,-1421),(4160,-1412),(4060,-1408),(3964,-1404)]
t,_=splprep(np.array(way,float).T,s=300,k=3);p=np.array(splev(np.linspace(0,1,1400),t)).T
def res(p,d):
    l=LineString(p);n=int(l.length/d);return np.array([l.interpolate(i/n*l.length).coords[0] for i in range(n+1)])
p=res(p,4);p=np.c_[gaussian_filter1d(p[:,0],4,mode='nearest'),gaussian_filter1d(p[:,1],4,mode='nearest')];p=res(p,4)
d=np.gradient(p,axis=0);dd=np.gradient(d,axis=0);cur=np.abs(d[:,0]*dd[:,1]-d[:,1]*dd[:,0])/np.linalg.norm(d,axis=1)**3
y=np.array([g(*q) for q in p]);h0,h1=[min(gl['h2_1']['points'],key=lambda a:abs(a[-1]-z))[1] for z in(p[0,1],p[-1,1])]
Y=gaussian_filter1d(y,34,mode='nearest');w=np.minimum(1,np.arange(len(p))/40);w=w*w*(3-2*w);Y=h0*(1-w)+Y*w;v=w[::-1];Y=h1*(1-v)+Y*v;Y=gaussian_filter1d(Y,5,mode='nearest')
print('road length',round(LineString(p).length),'tightest radius',round(1/cur.max()),'height',round(Y[0]),round(Y[-1]),'steepest %',round(100*np.abs(np.gradient(Y)/4).max(),1),'cut/fill',round((Y-y).min(),1),round((Y-y).max(),1))
HP=LineString(p);ROADS=ROAD.union(HP.buffer(W/2))
D19=box(4170,-1378,4300,-1235);LOOK=(4170,-2112);look=affinity.rotate(box(LOOK[0]-62,LOOK[1]-33,LOOK[0]+62,LOOK[1]+33),0)
stair=LineString([(4228,-2076),(4232,-1990),(4226,-1905),(4224,-1800),(4218,-1740),(4212,-1650),(4206,-1590),(4196,-1500),(4190,-1440)])
pools=[(4300,-1945,34,20),(4286,-1782,30,19),(4150,-1622,32,18),(4236,-1480,34,19)];casc=LineString([(4318,-2150),(4310,-2060),(4300,-1945),(4292,-1860),(4286,-1782),(4240,-1712),(4150,-1622),(4180,-1555),(4236,-1480)])
PO=[affinity.scale(Point(a,b).buffer(1),rx,rz) for a,b,rx,rz in pools]
glade=affinity.rotate(affinity.scale(Point(4185,-870).buffer(1),74,46),12);glade2=affinity.scale(Point(4600,-1010).buffer(1),40,62)
trail=LineString(spl([(4110,-1150),(4090,-1060),(4150,-960),(4190,-880),(4270,-820),(4300,-740),(4260,-655)]));trail2=LineString(spl([(3976,-900),(4050,-890),(4120,-880)]))
no=unary_union([ROADS.buffer(9),D19.buffer(10),look.buffer(4),stair.buffer(7),casc.buffer(9),*[q.buffer(5) for q in PO],glade,glade2,trail.buffer(6),trail2.buffer(6)])
area=unary_union([box(3745,-2330,4738,-655),box(4470,-2640,4738,-300),box(3745,-655,3990,-560)]);area=area.difference(box(3700,-1235,3930,-1090));pn,pa=prep(no),prep(area)
f=lambda s,k:(lambda q:(q-q.min())/(q.max()-q.min()))(gaussian_filter(np.random.RandomState(k).randn(700,320),s));soil,kind,tone=f(15,3),f(24,8),f(20,2)
F_=lambda G,x,z:float(G[min(699,max(0,int((z+2700)/4))),min(319,max(0,int((x-3700)/4)))])
T=[]
for size,tries in((1.3,1500),(1.02,4200),(.76,6500),(.52,5000)):
    for _ in range(tries):
        x,z=rng.uniform(3745,4738),rng.uniform(-2640,-560)
        if not pa.contains(Point(x,z)) or pn.contains(Point(x,z)): continue
        near=HP.distance(Point(x,z));den=F_(soil,x,z)+(.18 if near<52 else 0)
        if rng.random()>max(0,(den-.30)*2.6): continue
        sz=size*rng.uniform(.85,1.18)
        if any(math.hypot(x-a[0],z-a[1])<17.5*(sz+a[3])*(.55 if size<.6 else .68) for a in T if abs(a[0]-x)<40): continue
        k=F_(kind,x,z)+rng.gauss(0,.04);H_=(g(x,z)-60)/130+rng.gauss(0,.12)+(F_(tone,x,z)-.5)*.6
        kd=5 if k<.2 else 4 if k>.86 else 6 if rng.random()<.02 else 0            # 5 cedar, 4 pine, 6 zelkova, 0 cherry
        T.append((round(x,1),round(z,1),kd,round(sz,2),(1 if H_>.62 else 2 if H_>.16 else 3),rng.randrange(360)))
print('trees',len(T),np.bincount([a[2] for a in T]),'tints',np.bincount([a[4] for a in T if a[2]==0]),'beside the hairpins',sum(HP.distance(Point(a[0],a[1]))<50 for a in T))
pickle.dump(dict(p=p,Y=Y,T=T,look=look,LOOK=LOOK,stair=stair,pools=pools,casc=casc,glade=glade,glade2=glade2,trail=trail,trail2=trail2,ROAD=ROAD,HP=HP,D19=D19,area=area),open('plan.pkl','wb'))
# picture from above
S=1.0;X0_,Z0_=3700,-2680;wd,ht=1050,2160;xs=X0_+np.arange(wd);zs=Z0_+np.arange(ht)
hm=np.array([[g(x,z) for x in range(X0_,X0_+wd+8,8)] for z in range(Z0_,Z0_+ht+8,8)],float);hm=cv2.resize(hm,(wd,ht),interpolation=cv2.INTER_CUBIC);hm=gaussian_filter(hm,3);gz,gx=np.gradient(hm);sh=np.clip(1+(-gx*.8-gz*.6)*.9,.6,1.4)[...,None]
im=np.clip(np.array([112,164,140])*sh,0,255);cont=(np.abs((hm/10)%1-.5)>.47)[...,None];im=np.where(cont,im*.9,im).astype(np.uint8)
im=cv2.resize(im,None,fx=1.5,fy=1.5);S=1.5;Q=lambda c:((np.array(c,float)-[X0_,Z0_])*S*16).astype(int)
def poly(P,c):
    for q in getattr(P,'geoms',[P]): cv2.fillPoly(im,[Q(r.coords) for r in[q.exterior]+list(q.interiors)],c,cv2.LINE_AA,4)
def line(l,c,w): cv2.polylines(im,[Q(l.coords)],False,c,int(w*S),cv2.LINE_AA,4)
poly(ROAD.buffer(2),(215,222,226));poly(ROAD,(118,166,206));hw=ln('east_hwy_n').buffer(40);poly(hw,(98,96,94))
line(HP,(225,232,236),W+5);line(HP,(110,158,205),W);line(HP,(200,225,240),1.6)
for l in(trail,trail2): line(l,(120,165,195),7)
line(stair,(196,200,202),9);line(casc,(214,190,120),7);[poly(q,(206,178,96)) for q in PO]
poly(glade,(122,190,158));poly(glade2,(122,190,158));poly(look,(170,184,196));poly(D19.buffer(-8),(140,140,190))
C={1:(240,236,250),2:(214,204,246),3:(204,188,242)}
for a in sorted(T,key=lambda a:a[3]):
    x,yy=Q([a[:2]])[0].tolist();r=16.5*a[3]*(.62 if a[2]==5 else 1);c=C[a[4]] if a[2]==0 else {4:(74,112,66),5:(60,92,52),6:(76,140,96)}[a[2]]
    cv2.circle(im,(x+60,yy+70),int(r*S*16),(84,120,104),-1,cv2.LINE_AA,4)
    for k in range(6 if a[2]!=5 else 1):
        an=k*1.047+a[5];q=.45*r if a[2]!=5 else 0;cv2.circle(im,(int(x+q*math.cos(an)*S*16),int(yy+q*math.sin(an)*S*16)),int(r*(.62 if a[2]!=5 else 1)*S*16),tuple(int(v*(.93+.07*math.sin(an+2.2))) for v in c),-1,cv2.LINE_AA,4)
cv2.circle(im,tuple(Q([(4128,-2112)])[0].tolist()),int(26*S*16),(232,226,250),-1,cv2.LINE_AA,4)
cv2.imwrite('raw.png',im)

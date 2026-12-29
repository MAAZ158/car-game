import sys;sys.path.insert(0,'/home/claude/kita')
from kbase import *
import pickle
from PIL import Image,ImageDraw,ImageFont
F=pickle.load(open('lake.pkl','rb'));s=1.5;x0,z0,x1,z1=-4560,-3180,-1760,-740;im=np.zeros((int((z1-z0)*s),int((x1-x0)*s),3),np.uint8);P=lambda c:((np.array(c,float)[:,:2]-[x0,z0])*s).astype(int);p1=lambda x,z:tuple(int(v) for v in P([(x,z)])[0])
xs=(np.arange(im.shape[1])/s+x0+4750)/4;zs=(np.arange(im.shape[0])/s+z0+4750)/4;mx,mz=np.meshgrid(xs.astype(np.float32),zs.astype(np.float32))
cm=cv2.imread(D+'colormap.png');wm=((cm[...,0].astype(int)>cm[...,2]+30)*255).astype(np.uint8);w=cv2.GaussianBlur(cv2.remap(wm,mx,mz,1),(0,0),5)>127
T=pickle.load(open('terrain.pkl','rb'));tx=((np.arange(im.shape[1])/s+x0)-T['X0'])/4;tz=((np.arange(im.shape[0])/s+z0)-T['Z0'])/4;ax,az=np.meshgrid(tx.astype(np.float32),tz.astype(np.float32));ins=(ax>1)&(ax<T['s'].shape[1]-2)&(az>1)&(az<T['s'].shape[0]-2);ts=cv2.remap(T['s'].astype(np.float32),ax,az,1);tr=cv2.remap(T['river'].astype(np.float32),ax,az,1);tb=cv2.remap(T['BR'].clip(-9,99).astype(np.float32),ax,az,1);w=np.where(ins,(ts<0)|(tr>.5)|(tb<.5),w);th=cv2.remap(T['H'].astype(np.float32),ax,az,1)
h=np.array([[gy(x,z) for x in np.linspace(x0,x1,350)] for z in np.linspace(z0,z1,305)],np.float32);g=np.gradient(cv2.GaussianBlur(h,(0,0),1.5));sh=cv2.resize(np.clip(1+(g[0]+g[1])*.05,.72,1.2),(im.shape[1],im.shape[0]))
im[:]=np.clip(np.array((96,142,112))*sh[...,None],0,255);dd=np.where(ins&(tr<.5),np.clip((44.6-th)/20,0,1),.35)[...,None];im[w]=(np.array((196,176,128))*(1-dd)+np.array((132,94,50))*dd)[w]
for a in F['glades']: cv2.ellipse(im,p1(a[0],a[1]),(int(a[2]*s*.95),int(a[3]*s*.95)),0,0,360,(110,168,134),-1,16)
for p in F['paths']: cv2.polylines(im,[P(p.coords)],False,(150,188,206),int(9*s),16)
rdp=lambda l,c,wd: [cv2.fillPoly(im,[P(q.exterior.coords)],c,16) for q in getattr(l.buffer(wd,cap_style=2),'geoms',[l.buffer(wd,cap_style=2)])]
for l,wd,i,m in F['rd']:
    if m!='tunnel' and i not in F['STREET']: rdp(l,(78,74,70),wd/2)
for l,wd,i,m in F['rd']:
    if i in F['STREET'] or i=='lake_loop_br1': rdp(l,(128,166,196),wd/2)
for c in F['CIRC']: cv2.circle(im,p1(c[0],c[1]),int(c[2]*s),(128,166,196),-1,16);cv2.circle(im,p1(c[0],c[1]),int(c[3]*s),(90,150,116),-1,16)
C=F['CAR'];cv2.rectangle(im,p1(C[0]-C[2]/2,C[1]-C[3]/2),p1(C[0]+C[2]/2,C[1]+C[3]/2+16),(128,166,196),-1)
cv2.rectangle(im,p1(-3237,-1330),p1(-3107,-1200),(170,170,176),-1)
r=random.Random(2);K={1:(236,232,250),2:(214,200,246),3:(186,160,232)}
for t,k in sorted(zip(F['T'],F['tint']),key=lambda q:q[0][3]):
    c={4:(58,84,54),5:(84,150,120)}.get(t[2]) or K[k];R_=17*t[3];p=np.array(t[:2]);le=math.radians(t[5]);p=p+20*t[3]*math.sin(le)*np.array([math.cos(t[6]),math.sin(t[6])])
    cv2.circle(im,p1(*(p+[4,5])),int(R_*s),(72,104,82),-1,16)
    for _ in range(7): a=r.uniform(0,6.28);q=R_*r.uniform(.3,.62);v=r.uniform(.88,1.06);cv2.circle(im,p1(p[0]+q*math.cos(a),p[1]+q*math.sin(a)),int(R_*r.uniform(.34,.55)*s),tuple(min(255,int(u*v)) for u in c),-1,16)
def rect(x,z,w_,d,yaw,c): b=cv2.boxPoints((p1(x,z),(w_*s,d*s),yaw)).astype(int);cv2.fillPoly(im,[b],c,16);cv2.polylines(im,[b],True,(50,50,60),2,16)
rect(*F['PG'],55,55,0,(70,80,150));rect(*F['PG'],30,30,0,(90,100,190));rect(-2866,-2046,42,30,8,(80,90,110));b0,b1=F['bridge'];rect(-2858,(b0+b1)/2,12,b1-b0+8,0,(50,50,205))
for kd,v_,x,z,q_ in F['SH']: cv2.circle(im,p1(x,z),max(2,int({'rock':5,'reed':3.5,'lily':4.5}[kd]*q_*s)),{'rock':(150,156,158),'reed':(70,150,120),'lily':(110,170,120)}[kd],-1,16)
for x,z in F['stalls']: rect(x,z,11,6,0,r.choice([(60,70,210),(80,170,220),(200,190,240)]))
for x,z,a in F['mats']: rect(x,z,9,7,a,r.choice([(200,120,60),(90,90,220),(90,180,220)]))
for i in range(5): rect(-2700+i*13,-1934+i*1,5,14,-6,(90,130,170))
for i in range(5): rect(-2322+i*4,-2694+i*16,16,3,15,(40,50,200))
im=cv2.resize(im,None,fx=1600/im.shape[1],fy=1600/im.shape[1],interpolation=cv2.INTER_AREA);S=1600/(x1-x0);im=Image.fromarray(im[:,:,::-1]);d=ImageDraw.Draw(im);f=ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf',19)
for t,x,z in (('Lake Sakuya',-2600,-2280),('Island with tea house',-2860,-2135),('Red bridge',-2770,-1945),('Picnic lawn',-2560,-1805),('Food stalls',-2830,-1735),('Boats',-2570,-1932),('Pagoda',-3745,-1985),('Viewpoint',-1985,-2262),('Lake road',-2200,-2760),('Small torii gates',-2290,-2716),('Brook',-2500,-2700),('Brook',-3380,-2070),('Dealership',-3172,-1300),('Circle',-2375,-1110),('Circle',-3998,-3010),('Cedar slope',-2700,-3010),('River',-3420,-2960)): d.text(((x-x0)*S,(z-z0)*S),t,font=f,fill='white',stroke_width=3,stroke_fill=(40,40,40),anchor='mm')
im.save('Lake_map.jpg',quality=90);print(im.size)

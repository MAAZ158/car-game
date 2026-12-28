import sys;sys.path.insert(0,'/home/claude/kita');sys.argv=sys.argv
src=open('/home/claude/kita/v3d.py').read();a=src.index("exn=EX.buffer(13)");pre=src[:a].replace("open('plan.pkl','rb')","open('/home/claude/kita/plan.pkl','rb')")
import os;os.chdir('/home/claude/kita');exec(pre[:pre.index("LG=[]")]);os.chdir('/home/claude/drift')
P_=pickle.load(open('plan.pkl','rb'));cir,hill,POND,PAD,PLAZA,MEET,PADD,D05,AVE,coast,ROAD=[P_[k] for k in('CIR','hill','POND','PAD','PLAZA','MEET','PADD','D05','AVE','coast','ROAD')]
FL=[(-1395,500),(-1200,495),(-985,500),(-980,710),(-985,935),(-1200,945),(-1395,935),(-1580,505),(-1800,560),(-1960,640),(-1760,770),(-1880,800),(-1960,930),(-1840,930),(-1700,900),(-1940,1010)]
LG=[(x+dx,z+dz,.55) for x,z in FL for dx in(-34,0,34) for dz in(-34,0,34)]+[(-1487+i*28,640+j*24,1.1) for i in range(-2,3) for j in(-1,0,1)]+[(-1440,515,1.5)]+[(x,z,1.) for z in range(-20,410,40) for x in(-1520,-1476)]+[(x,1055,1.) for x in(-1280,-1250,-1220,-1000)]+[(hill.interpolate(t).x,hill.interpolate(t).y,.8) for t in range(20,1390,60)]
s2=pre[pre.index("LG=np.array(LG)"):];exec(s2)
G=lambda x,z:gy(x,z)
CAMB=(f.copy(),r.copy(),u.copy(),k,W,Hh,cam,out)
def quad(a,b,c_,d,col,e=0,lit=None): tri(a,b,c_,col,e,lit);tri(a,c_,d,col,e,lit)
CB=prep(cir.buffer(23));CK=prep(cir.buffer(26));HB=prep(hill.buffer(15));RP=prep(ROAD);RW=prep(ROAD.buffer(9));PP=prep(PAD.union(MEET).union(PADD));PZ=prep(PLAZA.union(AVE));WT=prep(POND);PT=prep(unary_union([p.buffer(5) for p in P_['paths']]))
hh=lambda x,z:G(x,z)+(13*math.exp(-((x+1850)**2+(z-190)**2)/9000)+9*math.exp(-((x+1950)**2+(z-330)**2)/5000) if z<410 and x<-1540 else 0)
st=8
for x in range(-2500,-600,st):
    for z in range(-420,1500,st):
        near=-2120<x<-940 and -70<z<1130;p=Point(x+st/2,z+st/2)
        sub=2 if near and (CK.intersects(box(x,z,x+st,z+st)) or HB.intersects(box(x,z,x+st,z+st)) or PZ.intersects(box(x,z,x+st,z+st)) or WT.intersects(box(x,z,x+st,z+st)) or RW.intersects(box(x,z,x+st,z+st))) else 1;w=st/sub
        for i in range(sub):
            for j in range(sub):
                a_,b_=x+i*w,z+j*w;p=Point(a_+w/2,b_+w/2);col=(60,60,66) if CB.contains(p) else ((196,60,54) if (int(a_+b_)//10)%2 else (225,225,225)) if CK.contains(p) else (70,70,76) if HB.contains(p) or PP.contains(p) else (62,62,70) if RP.contains(p) else (172,156,136) if PZ.contains(p) else (60,104,130) if WT.contains(p) else (168,150,122) if PT.contains(p) else (150,146,140) if RW.contains(p) else (84,114,66) if (x//24+z//24)%2 else (89,120,70)
                quad(*[V_ for V_ in(np.array([a_,hh(a_,b_),b_]),np.array([a_+w,hh(a_+w,b_),b_]),np.array([a_+w,hh(a_+w,b_+w),b_+w]),np.array([a_,hh(a_,b_+w),b_+w]))],col)
X_,Y_,Z_=np.eye(3)
def bx(c,w,h,d,col,e=0,X=X_,Z=Z_,Y=Y_):
    C=[c+X*w/2*i+Y*h*j+Z*d/2*k for i in(-1,1) for j in(0,1) for k in(-1,1)]
    for q in((0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5)): quad(*[C[t] for t in q],col,e)
def beam(a,b,t,col,e=0):
    d=b-a;L_=np.linalg.norm(d);d=d/L_;s=np.cross(d,Y_ if abs(d[1])<.95 else X_);s/=np.linalg.norm(s);bx(a,t,L_,t,col,e,s,np.cross(d,s),d)
V=lambda x,y,z:np.array([x,y,z],float)
# wheel: 16 cabins, two rims, spokes of light, legs
wx,wz=P_['WHEEL'];g=G(wx,wz);R_=70;hub=V(wx,g+82,wz);cc=[(255,80,120),(255,196,80),(90,220,255),(150,110,255)]
for s in(-6,6):
    for i in range(48):
        a,b=i*math.pi/24,(i+1)*math.pi/24
        for r_,t in((R_,1.6),(R_-9,1)): beam(hub+V(math.cos(a)*r_,math.sin(a)*r_,s),hub+V(math.cos(b)*r_,math.sin(b)*r_,s),t,(255,110,170) if r_==R_ else (255,206,130),1)
    for i in range(16): a=i*math.pi/8;beam(hub+V(0,0,s),hub+V(math.cos(a)*R_,math.sin(a)*R_,s),.9,(120,200,255) if i%2 else (255,150,200),1)
    for k in(-1,1): beam(V(wx+k*44,g,wz+s*3),hub+V(0,0,s*1.3),4,(226,222,214))
for i in range(16): a=i*math.pi/8+.1;c=hub+V(math.cos(a)*R_,math.sin(a)*R_-9,0);bx(c,9,8,8,[(190,60,60),(220,160,60),(60,130,180),(100,160,90)][i%4]);bx(c+V(0,3,0),9.4,3,8.4,(255,220,150),1)
bx(hub+V(0,-5,0),10,10,15,(255,230,170),1)
# coaster
cp=[coast.interpolate(t) for t in np.arange(0,coast.length+1,9)];hy=lambda i:30+17*math.sin(i*.13)+9*math.sin(i*.31+1)
for i,(p,q) in enumerate(zip(cp,cp[1:])):
    y0,y1=G(p.x,p.y)+hy(i),G(q.x,q.y)+hy(i+1);d=math.hypot(q.x-p.x,q.y-p.y)
    if d<1: continue
    n=V(-(q.y-p.y)/d,0,(q.x-p.x)/d)
    for s in(-3,3): beam(V(p.x,y0,p.y)+n*s,V(q.x,y1,q.y)+n*s,.9,(200,56,48))
    if i%2==0 and not CK.contains(p):
        for s in(-4.5,4.5): beam(V(p.x,G(p.x,p.y),p.y)+n*s*1.6,V(p.x,y0,p.y)+n*s,1.3,(206,198,182))
        for h in(12,24): 
            if h<hy(i)-3: beam(V(p.x,G(p.x,p.y)+h,p.y)+n*-6,V(p.x,G(p.x,p.y)+h,p.y)+n*6,.9,(206,198,182))
    if i%5==0: bx(V(p.x,y0+1,p.y),1.4,1.4,1.4,(255,196,110),1)
def cone(c,r,h,col,n=12,e=0):
    A_=[c+V(r*math.cos(t),0,r*math.sin(t)) for t in np.linspace(0,2*math.pi,n+1)]
    for i,(a,b) in enumerate(zip(A_,A_[1:])): tri(a,b,c+V(0,h,0),col if i%2 else (232,226,214),e)
# carousel
c=V(-1440,G(-1440,515),515);bx(c,34,1.5,34,(190,170,140));cone(c+V(0,15,0),24,11,(200,60,60),16)
for i in range(12): a=i*math.pi/6;q=c+V(18*math.cos(a),0,18*math.sin(a));beam(q,q+V(0,15,0),.8,(255,214,130),1);bx(q*1+V(0,13.4,0),2,2,2,(255,190,100),1)
bx(c,8,15,8,(255,200,130),1)
# gates
for x,z in((-1498,418),(-1498,-48),(-1495,836)):
    g_=G(x,z)
    for s in(-28,28): bx(V(x+s,g_,z),7,30,7,(176,62,56));cone(V(x+s,g_+30,z),6,9,(230,180,80),8)
    bx(V(x,g_+22,z),50,9,3,(176,62,56))
    for i in range(12): bx(V(x-24+i*4.4,g_+31,z),1.6,1.6,1.6,(255,200,110),1);bx(V(x-24+i*4.4,g_+20,z),1.6,1.6,4,(255,90,150),1)
# grandstands
for x0,x1,z0,z1,s in((-1411,-1393,560,770,1),(-1577,-1561,585,680,-1)):
    for i in range(5):
        x=(x0+3+i*3.2) if s<0 else (x1-3-i*3.2);bx(V(x,G(x,(z0+z1)/2),(z0+z1)/2),3.2,3+i*3,z1-z0,(120,126,140) if i%2 else (96,104,122))
    xb=x1-1 if s<0 else x0+1;bx(V((x0+x1)/2,G(x0,z0)+26,(z0+z1)/2),20,1.4,z1-z0+6,(60,66,80))
    for z in np.arange(z0,z1+1,35): beam(V(xb,G(xb,z),z),V(xb,G(xb,z)+26,z),1.6,(206,206,210))
    for z in np.arange(z0+8,z1,14): bx(V((x0+x1)/2,G(x0,z)+25,z),8,.8,1.4,(255,226,170),1)
# control tower, pits, tents, stalls, trucks
g_=G(-1490,794);bx(V(-1491,g_,794),78,14,16,(206,200,190));bx(V(-1491,g_+5,785.6),72,5,.6,(255,204,130),1);bx(V(-1460,g_,812),16,40,18,(214,208,198));bx(V(-1460,g_+30,812),19,7,21,(255,214,150),1);bx(V(-1460,g_+40,812),22,2,24,(170,60,56))
pal=[(60,120,200),(200,60,60),(225,225,220),(220,170,60),(70,70,80),(90,180,120)]
for i in range(6):
    x=-1439+25*i;y=G(x,876)
    for a_ in(-9,9):
        for b_ in(-7,7): beam(V(x+a_,y,876+b_),V(x+a_,y+9,876+b_),.7,(210,210,210))
    cone(V(x,y+9,876),14,6,pal[i],4);bx(V(x,y+8,876),3,.8,3,(255,226,170),1)
def car(x,z,a,col):
    y=hh(x,z)+.6;X=V(math.cos(a),0,math.sin(a));Z=V(-math.sin(a),0,math.cos(a));bx(V(x,y+.6,z),6.6,2.6,15,col,0,X,Z);bx(V(x,y+3.2,z)-Z*.8,5.4,2.1,7.4,(34,36,42),0,X,Z)
    for s in(-2.3,2.3): bx(V(x,y+1.8,z)+X*s-Z*7.6,1.3,.8,.4,(255,60,50),1,X,Z);bx(V(x,y+1.8,z)+X*s+Z*7.6,1.3,.8,.4,(255,244,214),1,X,Z)
rng=random.Random(4)
for z in(972,1012,1034,1090):
    for x in np.arange(-1284,-992,12.5):
        if rng.random()<.5: car(x,z,rng.choice([0,math.pi]),rng.choice(pal))
for x in(-1280,-1250,-1220,-1000): y=G(x,1058);bx(V(x,y+1.5,1058),20,11,10,rng.choice(pal));bx(V(x,y+6,1052.6),14,4.5,.6,(255,206,120),1)
for x,z in((-1538,505),(-1538,560),(-1424,590),(-1424,712),(-1540,745)): y=G(x,z);bx(V(x,y,z),13,9,10,(150,96,70));cone(V(x,y+9,z),10,5,rng.choice(pal),4);bx(V(x,y+3.5,z),13.6,3.5,10.6,(255,196,110),1)
# drifting cars and smoke
def puff(x,z,r): y=hh(x,z);[cone(V(x+rng.uniform(-r,r),y+rng.uniform(0,2),z+rng.uniform(-r,r)),rng.uniform(2.5,5),rng.uniform(3,6),(196,194,200),7) for _ in range(5)]
for t,o,sl in((430,4,.6),(470,-5,.7),(1050,3,-.6),(1700,0,.6),(2250,-6,-.5)):
    p,q=cir.interpolate(t),cir.interpolate(t+2);d=math.atan2(q.y-p.y,q.x-p.x);nx,nz=-math.sin(d),math.cos(d);car(p.x+nx*o,p.y+nz*o,d-math.pi/2+sl,rng.choice(pal));[puff(p.x+nx*o-math.cos(d)*k,p.y+nz*o-math.sin(d)*k,2+k*.12) for k in(9,14,20)]
for cx,cz,r,a in((-1290,640,72,.6),(-1290,790,70,3.6),(-1110,640,58,2)): x,z=cx+r*math.cos(a),cz+r*math.sin(a);car(x,z,a+.5,rng.choice(pal));[puff(cx+r*math.cos(a-k),cz+r*math.sin(a-k),3) for k in(.14,.22,.3)]
for cx,cz,r in((-1290,640,62),(-1290,790,62),(-1110,640,48),(-1110,790,48)):
    for i in range(40): a,b=i*math.pi/20,(i+1)*math.pi/20;y=G(cx,cz)+.5;ro=r+1.4;quad(*[V(cx+q*math.cos(t),G(cx+q*math.cos(t),cz+q*math.sin(t))+.5,cz+q*math.sin(t)) for q,t in((r,a),(ro,a),(ro,b),(r,b))],(230,186,70))
    for h in range(3): bx(V(cx,G(cx,cz)+h*2.4,cz),9-h*2,2.4,9-h*2,(40,40,44) if h%2 else (200,60,54))
for x,z in FL:
    y=hh(x,z);beam(V(x,y,z),V(x,y+48,z),1.6,(120,122,128));bx(V(x,y+46,z),9,4,3,(255,240,208),1)
for x,z in[(x,z) for z in range(0,400,40) for x in(-1520,-1476)]: y=G(x,z);beam(V(x,y,z),V(x,y+14,z),.7,(70,56,50));bx(V(x,y+13,z),2.4,2.6,2.4,(255,196,104),1)
for t in np.arange(20,1390,60): p,q=hill.interpolate(t),hill.interpolate(t+1);x,z=p.x-(q.y-p.y)*18,p.y+(q.x-p.x)*18;y=hh(x,z);beam(V(x,y,z),V(x,y+14,z),.7,(70,56,50));bx(V(x,y+13,z),2.2,2.4,2.2,(255,206,130),1)
for x,z in((-1240,150),(-1200,185),(-1290,190),(-1160,170)): y=G(x,z);bx(V(x,y+.4,z),8,2.4,5,(240,240,244));beam(V(x+3,y+2,z),V(x+4,y+9,z),1.2,(240,240,244))
g_=G(-1385,1020);bx(V(-1385,g_,1020),110,26,84,(190,180,166));bx(V(-1385,g_+4,1020),111,14,70,(255,220,170),1);bx(V(-1385,g_+26,1020),114,2,88,(70,74,86))
TC={1:(190,78,48),2:(44,82,54),3:(84,128,60),4:(72,112,56)}
for x,z,k,s in P_['trees']:
    y=hh(x,z);gl=glow(x,z);R=11*s;ring=[(math.cos(a),math.sin(a)) for a in np.linspace(0,6.283,8)]
    for h0,h1,q in(((0,8,1),(6,18,R*.7),(14,26,R*.5),(22,34,R*.3)) if k==2 else ((0,12,1),(9,16,R*.75),(14,24,R),(22,31,R*.62))):
        for a,b in zip(ring,ring[1:]):
            A=V(x+a[0]*q,y+h0*s,z+a[1]*q);B=V(x+b[0]*q,y+h0*s,z+b[1]*q);U=V(0,(h1-h0)*s,0);cc=(86,66,52) if q==1 else tuple(v*(.8+.06*(h0>12)+.12*(h0>20)) for v in TC[k])
            if k!=2: quad(A,B,B+U,A+U,cc,0,gl*.8);tri(A+U,B+U,V(x,y+(h1+2)*s,z),cc,0,gl*.8)
            else: tri(A,B,V(x,y+(h1+3)*s,z),cc,0,gl*.8)
# Kita's houses behind Drift Loop, as shapes
KB=pickle.load(open('/home/claude/kita/kb.pkl','rb'))
import kbase;sv=kbase.HH;kbase.HH=pickle.load(open('/home/claude/kita/kg.pkl','rb'))['HH']
for it in KB['IT']:
    if it[2]>-420 : y=it[3];a=math.radians(it[4]);X=V(math.cos(a),0,-math.sin(a));Z=V(math.sin(a),0,math.cos(a));w=24;bx(V(it[1],y-3,it[2]),w,20,w,(120,100,84),0,X,Z);bx(V(it[1],y+4,it[2]),w+.4,5,w*.5,(255,196,112),1,X,Z);cone(V(it[1],y+17,it[2]),18,8,(62,72,86),4)
end=src[src.index("P=[np.array(p)-cam for p in Pn]"):].replace("['./zn'","['/home/claude/kita/zn'");f,r,u,k,W,Hh,cam,out=CAMB;exec(end)

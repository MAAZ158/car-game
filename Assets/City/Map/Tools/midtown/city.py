import sys,math,numpy as np,pickle,random
src=open('/home/claude/rb/t/rm.py').read()
a=src.index("SS=2;NW");pre,post=src[:a],src[a:]
pre=pre.replace("t/mo.txt","/dev/null")
exec(pre);KF=k
GL={(255,214,150),(150,205,255),(255,232,196)}
post=post.replace("glow=col==(150,205,255)","glow=col in GL").replace("range(-900","range(-900")
random.seed(4);PY=18.5
def lit(q,y,h,front=None):
    r=list(q.exterior.coords)[:-1];c_=np.array(q.centroid.coords[0])
    for i in range(len(r)):
        a_,b_=np.array(r[i]),np.array(r[(i+1)%len(r)]);Ld=np.linalg.norm(b_-a_)
        if Ld<5: continue
        d_=(b_-a_)/Ld;n_=np.array([d_[1],-d_[0]])
        if n_@((a_+b_)/2-c_)<0:n_=-n_
        m=max(1,int(Ld/8));cw=Ld/m
        for e in range(int(h/12.5)):
            for g_ in range(m):
                if random.random()<.5:
                    p0=a_+d_*(g_*cw+1.2)+n_*.35;p1=a_+d_*((g_+1)*cw-1.2)+n_*.35;y0=y+e*12.5+3;y1=y0+7
                    F.append(([np.array([p0[0],y0,p0[1]]),np.array([p1[0],y0,p1[1]]),np.array([p1[0],y1,p1[1]]),np.array([p0[0],y1,p0[1]])],np.array([n_[0],0,n_[1]]),(255,214,150) if random.random()<.8 else (150,205,255),1))
def tw(k,x,z,f_,near=True):
    w,d,h=KT['Mid_'+k] if 'Mid_'+k in KT else dict(Exchange=(120,84,70),Gate=(120,60,150),Garage=(150,100,45),Low=(46,40,64))[k]
    if k=='Twin':
        for uu in(-65,65): one(x+uu*abs(f_[1]),z+uu*abs(f_[0]),60,60,h,f_,False)
        for yy in(86,164): boxf((x,PY+yy,z),(1,0,0),(0,1,0),(0,0,1),(76,9,11),(150,180,200))
        return
    one(x,z,w,d,h,f_,k=='SkyTower')
def one(x,z,w,d,h,f_,rnd):
    f2=np.array(f_,float);s2=np.array([-f2[1],f2[0]]);c2=np.array([x,z])
    q=Point(x,z).buffer(w/2*(.86 if rnd else 1),6) if rnd else Polygon([c2+s2*a*w/2+f2*e*d/2 for a,e in((-1,-1),(1,-1),(1,1),(-1,1))]).buffer(-5).buffer(5,2)
    q=Polygon(list(q.exterior.coords))
    poly(q.buffer(-1),PY,PY+20,(255,232,196));poly(q,PY+20,PY+h,(44,64,104));lit(q,PY+22,h-26)
    r=list(q.exterior.coords)
    for i in range(0,len(r)-1): boxf((r[i][0],PY+10,r[i][1]),(1,0,0),(0,1,0),(0,0,1),(1.6,20,1.6),(196,190,180))
    for i in range(1,int(h/50)+1): poly(q.buffer(.7),PY+20+i*50-2.5 if i*50<h-20 else PY+h-2,PY+20+i*50 if i*50<h-20 else PY+h,(182,196,210))
    if rnd: poly(Point(x,z).buffer(w/2,12),PY+h-44,PY+h-26,(255,232,196));poly(Point(x,z).buffer(w/2+1,12),PY+h-26,PY+h-22,(190,200,212));poly(Point(x,z).buffer(w/2-4,12),PY+h-22,PY+h,(60,80,120));poly(Point(x,z).buffer(w/2-2,12),PY+h,PY+h+2,(190,200,212))
def tree(x,z,s=1.):
    poly(Point(x,z).buffer(.7,3),PY,PY+11*s,(110,90,70))
    for a_,b_,r_ in((9,14,5),(13,20,7.5),(19,25,5.5)): poly(Point(x,z).buffer(r_*s,3),PY+a_*s,PY+b_*s,(86,124,64))
def car(x,z,ang,col):
    y=PY-.4;ca,sa=math.cos(ang),math.sin(ang);ax=(ca,0,sa);az=(-sa,0,ca)
    boxf((x,y+2.9,z),ax,(0,1,0),az,(16,2.2,7.4),col);boxf((x-.8*ca,y+4.7,z-.8*sa),ax,(0,1,0),az,(7.5,1.7,6),(28,32,42))
    for a_ in(-5,5):
        for b_ in(-3.5,3.5): boxf((x+a_*ca-b_*sa,y+1.5,z+a_*sa+b_*ca),ax,(0,1,0),az,(3,3,.8),(20,20,22))
    boxf((x+8*ca,y+3.1,z+8*sa),ax,(0,1,0),az,(.4,.7,6.4),(255,232,196));boxf((x-8*ca,y+3.3,z-8*sa),ax,(0,1,0),az,(.4,.6,6.4),(200,40,40))
def slab(x0,z0,x1,z1,y,col,t=.5): boxf(((x0+x1)/2,y-t/2,(z0+z1)/2),(1,0,0),(0,1,0),(0,0,1),(x1-x0,t,z1-z0),col)
N_,S_,E_,W2_=(0,-1),(0,1),(1,0),(-1,0)
# towers round the square
CORE=[('SkyTower',-152,1251,S_),('Slab',-238,1259,S_),('Slab',-66,1259,S_),('Twin',160,1240,S_),('Twin',160,1420,N_)]
taken_=box(-280,1205,-24,1510)
items,_,_,_=pickle.load(open('/home/claude/mid/lay.pkl','rb'))
for k,x,z,f_ in CORE: tw(k,x,z,f_)
for k,x,z,f_ in items:
    if k in('Landmark','Twin'): continue
    w,d,h=KT.get('Mid_'+k,(60,60,60))
    if taken_.distance(Point(x,z))<44 and -290<x<-10: continue
    if eye[1]>100 and z>1520: continue
    if 800<z<2150: tw(k,float(x),float(z),f_)
tw('Round',-245,1150,W2_);tw('Office',-55,1150,E_)
for i in range(8): 0 if eye[1]>100 and i>4 else one(-420-(i%2)*70,1120+i*62,50,50,62+(i*37)%30,E_,False)
# boulevard: from the west avenue between the twin towers
P=(-277,1306,-26,1501)
slab(-277,1200,-26,1501,PY+.02,(182,180,174));slab(55,1271,266,1389,PY+.02,(182,180,174))
slab(-296,1308,284,1352,PY+.25,(46,48,56),.4)
for x in range(-280,280,16):
    if not -10<x<40: slab(x,1329.6,x+8,1330.4,PY+.32,(235,235,235),.1)
for x in(-288,-22,44,272):
    for z in range(1311,1351,5): slab(x-5,z,x+5,z+2.6,PY+.34,(235,235,235),.1)
for x in range(-262,-30,26):
    if abs(x+152)>22: tree(x,1360)
for x in range(-262,-30,26):
    if abs(x+152)>40: tree(x,1301,.8)
for x in(66,92,118,202,228,254): tree(x,1300);tree(x,1360)
# square: long water axis to the sky tower, lawns with trees, two glass metro entrances, two glass pavilions
slab(-168,1376,-136,1488,PY+.5,(214,212,206),.6);slab(-165,1379,-139,1485,PY+.62,(58,104,150),.3)
for k in range(9):
    for sx in(-158,-146):
        hj=9+11*math.sin(math.pi*(k+.5)/9);poly(Point(sx,1385+k*11.5).buffer(.7,3),PY+.6,PY+hj,(205,228,246));poly(Point(sx,1385+k*11.5).buffer(1.5,4),PY+.6,PY+2,(150,205,255))
for s in(-1,1):
    x0,x1=sorted((-152+s*34,-152+s*76));slab(x0,1380,x1,1440,PY+.9,(214,212,206),1);slab(x0+1.5,1381.5,x1-1.5,1438.5,PY+1.1,(78,112,62),.4)
    for ax_ in(45,65):
        for zz in(1390,1410,1430): tree(-152+s*ax_,zz,.95)
    # glass pavilion (cafe) at the south, metro entrance at the outer corner
    cx_=-152+s*56;q=box(cx_-20,1456,cx_+20,1480);poly(q.buffer(-1.5),PY,PY+10,(255,232,196))
    for px in(-20,-10,0,10,20):
        for pz in(1456,1480): boxf((cx_+px,PY+6,pz),(1,0,0),(0,1,0),(0,0,1),(.8,12,.8),(120,124,132))
    slab(cx_-23,1453,cx_+23,1483,PY+13.2,(226,224,218),1.2)
    mx=-152+s*104;q=box(mx-9,1440,mx+9,1478);poly(q,PY,PY+11,(150,185,215));F[-10:]=[(p,n,c_,.45 if c_==(150,185,215) else al) for p,n,c_,al in F[-10:]]
    slab(mx-10,1439,mx+10,1479,PY+12,(226,224,218),1);slab(mx-10.3,1438.7,mx+10.3,1439.4,PY+11,(150,205,255),1)
    for zz in range(1372,1432,12): # show bays
        slab(mx-12,zz,mx+12,zz+.6,PY+.1,(235,235,235),.1)
    for zz,co in((1378,(200,40,40)),(1390,(235,175,40)),(1414,(60,130,220))): car(mx,zz,0 if s<0 else math.pi,co)
# glass footbridge over the avenue: from the square's tower to the twin tower
def bridge(x0,x1,z,yb):
    slab(x0,z-6,x1,z+6,PY+yb,(214,212,206),1.4)
    for sg in(-6,6): boxf(((x0+x1)/2,PY+yb+5.5,z+sg),(1,0,0),(0,1,0),(0,0,1),(x1-x0,11,.4),(150,190,220),.4);boxf(((x0+x1)/2,PY+yb-.8,z+sg*.8),(1,0,0),(0,1,0),(0,0,1),(x1-x0,.4,.6),(150,205,255))
    slab(x0,z-6.5,x1,z+6.5,PY+yb+12,(214,212,206),.9)
    for x in np.arange(x0,x1+1,(x1-x0)/8):
        for sg in(-6,6): boxf((x,PY+yb+5.5,z+sg),(1,0,0),(0,1,0),(0,0,1),(.8,11,.8),(120,124,132))
bridge(-28,66,1258,27)
for x,z,an,co in((-205,1319,math.pi,(230,230,232)),(-90,1340,0,(40,42,50)),(-235,1341,0,(200,40,40)),(100,1319,math.pi,(235,175,40)),(5,1420,math.pi/2,(230,230,232)),(26,1290,-math.pi/2,(60,130,220)),(-60,1527,math.pi,(200,40,40)),(-190,1541,0,(40,42,50))): car(x,z,an,co)
for x in range(-250,-30,44): 
    for z in(1305,1355): boxf((x+13,PY+10,z),(1,0,0),(0,1,0),(0,0,1),(.7,20,.7),(70,74,82));boxf((x+13,PY+20,z+(3 if z<1330 else -3)),(1,0,0),(0,1,0),(0,0,1),(1.4,.5,7),(255,232,196))
k=KF;exec(post)

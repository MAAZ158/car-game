import sys,math,random
src=open('/home/claude/rb/t/rm.py').read().replace("t/mo.txt","/dev/null")
a=src.index("SS=2;NW");pre,post=src[:a],src[a:]
exec(pre);CAM=(f,r,u,k)
random.seed(3);Y=15.;SKIP=float(sys.argv[5]) if len(sys.argv)>5 else 0
def move(m,dx,dz):
    d_=np.array([dx,0,dz],float)
    for n_ in range(m,len(F)):
        a_=F[n_];F[n_]=([p+d_ for p in a_[0]],a_[1],a_[2],a_[3])
W1,W2,COOL=(255,205,130),(255,150,70),(255,90,70);HOT=(255,120,30);GREEN=(190,235,215)
GL={W1,W2,COOL,HOT,GREEN}
post=post.replace("'t/z'","'/home/claude/rb/t/z'").replace("glow=col==(150,205,255)","glow=col in GL").replace("Point(-20,1330))<600","Point(-3600,2920))<1500").replace("range(-900,900,100)","range(-5400,-1600,50)").replace("np.arange(-900,900,100)","np.arange(-5400,-1600,50)").replace("np.arange(600,2100,100)","np.arange(1900,3900,100)").replace(",17.6,az",",14.9,az").replace("18.0,zz","15.2,zz").replace("(104,102,104)","(74,88,56)")
def B3(x,z,w,d,y0,y1,c): boxf((x,(y0+y1)/2,z),(1,0,0),(0,1,0),(0,0,1),(w,y1-y0,d),c)
def cyl(x,z,r,y0,y1,c,n=10): poly(Point(x,z).buffer(r,n//2),y0,y1,c)
def rod(p,q,w,c):
    p,q=np.array(p,float),np.array(q,float);d=q-p;L=np.linalg.norm(d);d/=L;h=np.array([0,1.,0]) if abs(d[1])<.95 else np.array([1.,0,0]);a_=np.cross(d,h);a_/=np.linalg.norm(a_);b_=np.cross(a_,d);boxf((p+q)/2,a_,b_,d,(w,w,L),c)
def lampdots(pts,c=W1,s=1.6):
    for p in pts: boxf(p,(1,0,0),(0,1,0),(0,0,1),(s,s,s),c)
RUST,STEEL,DARK_,RED,WHITE,CONC=(128,80,58),(120,124,130),(62,64,70),(176,52,42),(206,204,198),(150,146,140)
def chimney(x,z,h,r=9):
    n=9
    for i in range(n): cyl(x,z,r*(1.25-.45*i/n),Y+h*i/n,Y+h*(i+1)/n,(RED if i%2 else WHITE) if i>=n-5 else CONC)
    for i in(4,6.6,9):
        for t in range(4): lampdots([(x+(r*1.0)*math.cos(t*1.57),Y+h*i/n,z+(r*1.0)*math.sin(t*1.57))],COOL,2.4)
def hall(x,z,w,d,h,c,lit=W1,drive=False,saw=6):
    if drive:
        for s in(-1,1): B3(x,z+s*(d/2-2),w,4,Y,Y+h,c)
        B3(x,z,w,d,Y+h,Y+h+2,(70,66,66))
        for s in(-1,1):
            for t in(-1,1): B3(x+s*(w/2-1),z+t*(d/2-(d-46)/4),2,(d-46)/2,Y,Y+h,c)
            B3(x+s*(w/2-1),z,2,46,Y+34,Y+h,c);B3(x+s*(w/2+.3),z,1,48,Y+34,Y+36,W2)
        B3(x,z-d*.27,w*.8,9,Y+.3,Y+4,HOT);B3(x,z+d*.27,w*.8,9,Y+.3,Y+4,HOT)
        for t in(-60,20,80): cyl(x+t,z-d*.27,10,Y+8,Y+30,(70,60,58));cyl(x+t,z-d*.27,8,Y+30,Y+31,HOT)
    else: B3(x,z,w,d,Y,Y+h,c)
    for i in range(saw):
        xx=x-w/2+w*(i+.5)/saw;B3(xx,z,w/saw*.9,d,Y+h,Y+h+7,(84,78,76));
        for s in(-1,1): B3(xx,z+s*(d/2+.2),w/saw*.7,.5,Y+h+1.5,Y+h+5.5,lit)
    for s in(-1,1):
        for i in range(int(w/14)):
            if random.random()<.65: B3(x-w/2+9+i*14,z+s*(d/2+.3),8,.6,Y+h*.55,Y+h*.78,lit)
    for i in range(int(w/28)+1):
        for s in(-1,1): B3(x-w/2+i*28,z+s*(d/2+.6),2,1.6,Y,Y+h,(70,58,54))
def rack(x0,z0,x1,z1,y=30):
    L_=math.hypot(x1-x0,z1-z0);n=max(2,int(L_/34));al=abs(x1-x0)>abs(z1-z0)
    for i in range(n+1):
        x,z=x0+(x1-x0)*i/n,z0+(z1-z0)*i/n
        for s in(-7,7): B3(x+(0 if al else s),z+(s if al else 0),1.6,1.6,Y,Y+y+6,STEEL)
        B3(x,z,1.6 if al else 16,16 if al else 1.6,Y+y-2,Y+y-.6,STEEL);lampdots([(x,Y+y-3,z)],W1,1.8)
    for k_,(o,c,w) in enumerate(((-5,(150,150,152),2.6),(-1.5,(168,120,60),2),(1.8,(96,130,140),2.6),(5,(150,66,52),2))):
        rod((x0+(0 if al else o),Y+y+w/2,z0+(o if al else 0)),(x1+(0 if al else o),Y+y+w/2,z1+(o if al else 0)),w,c)
def column(x,z,r,h):
    cyl(x,z,r,Y,Y+h,(166,166,164));
    for i in range(1,int(h/20)+1):
        cyl(x,z,r+3,Y+i*20-1,Y+i*20,(90,92,98))
        lampdots([(x+(r+3)*math.cos(t),Y+i*20+3,z+(r+3)*math.sin(t)) for t in(.4,1.9,3.5,5.1)],W1 if i%3 else GREEN,1.7)
def tank(x,z,r,h):
    cyl(x,z,r,Y,Y+h,(176,172,164),14);cyl(x,z,r+.8,Y+h-1.5,Y+h,(110,110,112),14);lampdots([(x+(r+1)*math.cos(t),Y+h+2,z+(r+1)*math.sin(t)) for t in np.arange(0,6.2,1.05)],W1,1.6)
def sphere(x,z,r):
    for i in range(8):
        a0,a1=[-1+2*j/8 for j in(i,i+1)];rr=r*math.sqrt(max(.05,1-((a0+a1)/2)**2));cyl(x,z,rr,Y+r+8+a0*r,Y+r+8+a1*r,(190,186,178),12)
    for t in range(6): rod((x+r*.9*math.cos(t*1.05),Y,z+r*.9*math.sin(t*1.05)),(x+r*.9*math.cos(t*1.05),Y+r+8,z+r*.9*math.sin(t*1.05)),1.6,STEEL)
    lampdots([(x,Y+2*r+10,z)],COOL,2.4)
def car(x,z,ang,col,y=Y+.3,junk=False):
    ca,sa=math.cos(ang),math.sin(ang);ax=(ca,0,sa);az=(-sa,0,ca)
    boxf((x,y+2.6,z),ax,(0,1,0),az,(16,2.4,7.4),col);boxf((x-.8*ca,y+4.5,z-.8*sa),ax,(0,1,0),az,(7.5,1.6,6),(30,32,38))
    if not junk:
        for a_ in(-5,5):
            for b_ in(-3.5,3.5): boxf((x+a_*ca-b_*sa,y+1.5,z+a_*sa+b_*ca),ax,(0,1,0),az,(3,3,.8),(20,20,22))
        boxf((x+8*ca,y+3,z+8*sa),ax,(0,1,0),az,(.4,.7,6.4),(255,205,130));boxf((x-8*ca,y+3.2,z-8*sa),ax,(0,1,0),az,(.4,.6,6.4),COOL)
def truck(x,z,ang,col):
    ca,sa=math.cos(ang),math.sin(ang);ax=(ca,0,sa);az=(-sa,0,ca)
    boxf((x-6*ca,Y+9,z-6*sa),ax,(0,1,0),az,(34,11,9),col);boxf((x+16*ca,Y+6.5,z+16*sa),ax,(0,1,0),az,(8,9,9),(200,200,204));boxf((x,Y+2.5,z),ax,(0,1,0),az,(40,2.4,6),(30,30,32))
YEL,BLK=(216,168,48),(34,34,38)
def smoke(x,y,z,r,n,dx=.9,c=(150,150,162),a0=.34,up=1.):
    for i in range(n):
        t=i/n;R_=r*(1+2.6*t);p=(x+dx*r*3.0*t*n*.42+random.uniform(-r,r)*.6*t,y+r*1.25*i*up,z+random.uniform(-r,r)*.7*t)
        for q in(-.5,0,.5):
            rr=R_*math.sqrt(1-q*q);y0=p[1]+q*R_
            F.append(([np.array([p[0]+rr*math.cos(w_),y0,p[2]+rr*math.sin(w_)]) for w_ in np.arange(0,6.28,.63)],np.array([0,1,0]),c,a0*(1-t)*.55))
            fr=np.array([math.cos(.6),0,math.sin(.6)])
        for ang in(0,1.05,2.1):
            ca,sa=math.cos(ang),math.sin(ang);F.append(([np.array([p[0]+R_*ca*math.cos(w_),p[1]+R_*math.sin(w_),p[2]+R_*sa*math.cos(w_)]) for w_ in np.arange(0,6.28,.52)],np.array([0,1,0]),c,a0*(1-t)))
def rail_(x0,x1,z,y):
    B3((x0+x1)/2,z,x1-x0,.4,y+3.4,y+3.8,YEL)
    for x in np.arange(x0,x1+.1,8): B3(x,z,.5,.5,y,y+3.6,YEL)
def fence(x0,z0,x1,z1,gaps=()):
    al=abs(x1-x0)>abs(z1-z0);L_=abs(x1-x0)+abs(z1-z0)
    for t in np.arange(0,L_,10):
        x,z=(x0+t,z0) if al else (x0,z0+t);p=x if al else z
        if any(a<=p<=b for a,b in gaps): continue
        B3(x,z,.7,.7,Y,Y+9,STEEL);xc,zc=(x+5,z) if al else (x,z+5)
        boxf((xc,Y+4.4,zc),(1,0,0),(0,1,0),(0,0,1),(10,8,.2) if al else (.2,8,10),(150,156,164),.26);B3(xc,zc,*((10,.4) if al else (.4,10)),Y+8.4,Y+8.8,STEEL)
def gate(x,z):
    B3(x-30,z,13,11,Y,Y+11,(196,190,176));B3(x-30,z+5.6,9,.4,Y+4,Y+8.5,W1);B3(x-30,z,15,13,Y+11,Y+12,(90,94,100))
    B3(x-20,z,1.6,1.6,Y,Y+4.5,YEL)
    for i in range(8): B3(x-18+i*4.4,z,4.4,.7,Y+3.6,Y+4.4,(RED if i%2 else WHITE))
    for t in range(9): B3(x-18+t*4.5,z-6,2.4,3,Y+.3,Y+.5,YEL)
def drum(x,z,c,y=Y): cyl(x,z,1.7,y,y+4.6,c,8);cyl(x,z,1.85,y+2.1,y+2.5,BLK,8)
def drums(x,z,n=6):
    for i in range(n): drum(x+(i%3)*3.8,z+(i//3)*3.8,random.choice([(40,90,150),(170,60,44),(200,150,50),(90,100,96)]))
def pallet(x,z,h=5): B3(x,z,8,7,Y,Y+1,(140,104,66));B3(x,z,7.4,6.4,Y+1,Y+h,random.choice([(160,130,90),(120,130,140),(170,160,140)]))
def hcyl(x,y,z,r,L_,c,al=True):
    n=12
    for i in range(n):
        a0,a1=[2*math.pi*j/n for j in(i,i+1)]
        P_=lambda t,e:np.array([x+e*L_/2,y+r*math.sin(t),z+r*math.cos(t)]) if al else np.array([x+r*math.cos(t),y+r*math.sin(t),z+e*L_/2])
        m=(a0+a1)/2;nn=np.array([0,math.sin(m),math.cos(m)]) if al else np.array([math.cos(m),math.sin(m),0])
        F.append(([P_(a0,-1),P_(a1,-1),P_(a1,1),P_(a0,1)],nn,c,1))
        for e in(-1,1):
            ce=np.array([x+e*L_/2,y,z]) if al else np.array([x,y,z+e*L_/2]);F.append(([P_(a0,e),P_(a1,e),ce,ce],np.array([e,0,0.]) if al else np.array([0,0,1.*e]),tuple(int(v*.7) for v in c),1))
def mast(x,z,h=52):
    B3(x,z,1.8,1.8,Y,Y+h,STEEL)
    for o in(-5,0,5): B3(x+o,z,4,2,Y+h,Y+h+3,(255,205,130))
def conveyor(p,q,w=6):
    rod(p,q,w,(98,94,92));L_=math.hypot(q[0]-p[0],q[2]-p[2]);n=max(1,int(L_/40))
    for i in range(1,n+1):
        t=i/(n+1);x,y,z=[p[j]+(q[j]-p[j])*t for j in range(3)]
        for o in(-3,3): B3(x,z+o,1.4,1.4,Y,y,STEEL)
        lampdots([(x,y+5,z)],W1,1.7)
def pylon(x,z,h=130):
    for i in range(6):
        a0,a1=[11*(1-.85*j/6) for j in(i,i+1)];y0,y1=Y+h*i/6,Y+h*(i+1)/6
        for sx in(-1,1):
            for sz in(-1,1): rod((x+sx*a0,y0,z+sz*a0),(x+sx*a1,y1,z+sz*a1),1.2,STEEL)
        for sz in(-1,1): rod((x-a0,y0,z+sz*a0),(x+a1,y1,z+sz*a1),.8,STEEL);rod((x+a0,y0,z+sz*a0),(x-a1,y1,z+sz*a1),.8,STEEL)
    for yy,w in((h*.7,34),(h*.85,28),(h,20)): B3(x,z,2,w*2,Y+yy-1,Y+yy,STEEL)
    lampdots([(x,Y+h+3,z)],COOL,2.6)
def wires(a,b,h=130):
    for yy,w in((h*.7,34),(h*.85,28),(h,20)):
        for s_ in(-1,1):
            P0=[(a[0]+(b[0]-a[0])*t,Y+yy-2-14*4*t*(1-t),a[1]+(b[1]-a[1])*t+s_*w) for t in np.linspace(0,1,9)]
            for i in range(8): rod(P0[i],P0[i+1],.5,(30,30,34))
def forklift(x,z,ang=0):
    ca,sa=math.cos(ang),math.sin(ang);ax=(ca,0,sa);az=(-sa,0,ca)
    boxf((x,Y+3,z),ax,(0,1,0),az,(8,3.4,5),YEL);boxf((x-.5*ca,Y+8.4,z-.5*sa),ax,(0,1,0),az,(5,.5,4.6),BLK)
    for a_ in(-2.8,2): 
        for b_ in(-2,2): boxf((x+a_*ca-b_*sa,Y+6.4,z+a_*sa+b_*ca),ax,(0,1,0),az,(.4,4,.4),BLK)
    boxf((x+4.6*ca,Y+6,z+4.6*sa),ax,(0,1,0),az,(.7,11,4),STEEL);boxf((x+7*ca,Y+1.4,z+7*sa),ax,(0,1,0),az,(5,.4,3.4),STEEL)

import pickle
LY=pickle.load(open('/home/claude/tek/lay.pkl','rb'))
JC=[(150,60,50),(70,96,130),(170,140,60),(120,124,128),(84,110,84),(160,96,50),(190,186,180)]
TC=[(190,60,50),(60,96,150),(210,206,198),(220,160,50),(70,120,100)]
def at(x,z,a,fn):
    m=len(F);fn();c_,s_=math.cos(math.radians(a)),math.sin(math.radians(a))
    for n_ in range(m,len(F)):
        pts,n,col,al=F[n_];F[n_]=([np.array([x+p[0]*c_-p[2]*s_,p[1],z+p[0]*s_+p[2]*c_]) for p in pts],np.array([n[0]*c_-n[2]*s_,n[1],n[0]*s_+n[2]*c_]),col,al)
def furnace():
    x=z=0;cyl(x,z,34,Y,Y+22,(96,78,70));cyl(x,z,27,Y+22,Y+70,(112,70,54));cyl(x,z,20,Y+70,Y+120,(120,76,58));cyl(x,z,9,Y+120,Y+158,(90,84,82));cyl(x,z,35,Y+8,Y+10,HOT)
    for i in range(1,8): cyl(x,z,30 if i<4 else 23,Y+i*17,Y+i*17+1.2,(80,80,86));lampdots([((31 if i<4 else 24)*math.cos(t),Y+i*17+4,(31 if i<4 else 24)*math.sin(t)) for t in np.arange(.2,6.2,.9)],W1,1.8)
def silos():
    for i in(-1,0,1): cyl(i*25,0,10.5,Y,Y+92,(140,136,130));cyl(i*25,0,11,Y+92,Y+98,(96,92,92));lampdots([(i*25,Y+101,0)],COOL,2.4)
def columns():
    for x,z,h,r_ in((-28,4,146,8),(0,-6,104,9),(27,5,82,10)): column(x,z,r_,h)
    rod((-28,Y+60,4),(0,Y+60,-6),3,(168,120,60));rod((0,Y+44,-6),(27,Y+44,5),3,(150,66,52))
def cooling():
    for i in range(12):
        t=i/11;cyl(0,0,51*math.sqrt(1+((t-.72)/.62)**2)*.66,Y+146*i/12,Y+146*(i+1)/12,(164,160,154),18)
    lampdots([(40*math.cos(t),Y+148,40*math.sin(t)) for t in np.arange(0,6.2,1.05)],COOL,2.4);smoke(0,Y+150,0,28,7,.5,(196,200,210),.28)
def coal():
    for i in range(6): cyl(0,0,23*(1-i/6),Y+i*3.4,Y+i*3.4+3.4,(44,42,44))
def coils():
    for i in range(6):
        for j in range(2): hcyl(-24+i*10,Y+4.6,-5+j*10,4.6,8.4,(142,148,156) if (i+j)%3 else (124,92,70),False)
def ycrane():
    for sx in(-90,90):
        for sz in(-21,21): B3(sx,sz,4,4,Y,Y+44,YEL)
        B3(sx,0,5,48,Y+44,Y+49,YEL)
    for zz in(-21,21): B3(0,zz,186,3.4,Y+44,Y+47.5,YEL)
    B3(20,0,7,46,Y+47,Y+51,(196,150,40));rod((20,Y+47,0),(20,Y+20,0),1,BLK)
def scrapc():
    for s_ in(-1,1):
        for x in(-34,34): rod((x+s_*4,Y,s_*26),(x,Y+60,s_*8),4,YEL)
    rod((-50,Y+62,0),(50,Y+62,0),6,YEL);rod((14,Y+60,0),(14,Y+34,0),1,BLK);cyl(14,0,8,Y+30,Y+34,(60,62,68));car(14,0,.4,JC[0],Y+24,True)
def stack():
    for l in range(random.choice((2,3,3,4))): car(random.uniform(-.8,.8),0,random.uniform(-.12,.12),random.choice(JC),Y+l*4.6,True)
def drift():
    cyl(0,0,86,Y,Y+.4,(58,58,64),20)
    for r_ in(46,30):
        for t in np.arange(0,6.28,.12): boxf((r_*math.cos(t),Y+.55,r_*math.sin(t)),(math.sin(t),0,-math.cos(t)),(0,1,0),(math.cos(t),0,math.sin(t)),(r_*.13,.1,1.4),(30,30,32))
    for t in np.arange(0,6.28,.115):
        if not(1.2<t<1.7 or 4.4<t<4.9): cyl(78*math.cos(t),60*math.sin(t),3.4,Y+.4,Y+4.6,(200,60,50) if int(t/.115)%4<2 else (214,210,204),8)
def diner():
    B3(0,0,66,26,Y,Y+15,(176,170,160));B3(0,13.4,58,.6,Y+4,Y+12,W1);B3(0,0,70,30,Y+15,Y+16.4,(180,60,50));B3(-38,0,2,2,Y,Y+34,STEEL);B3(-38,0,24,2,Y+28,Y+40,(180,60,50));B3(-38,1.2,19,.6,Y+30,Y+38,W1)
def fuel():
    B3(0,0,80,44,Y+20,Y+23,(200,196,188));B3(0,0,78,42,Y+19.4,Y+20,W1)
    for sx in(-30,30):
        for sz in(-14,14): B3(sx,sz,2.4,2.4,Y,Y+20,STEEL)
def water():
    for t in range(4): rod((12*math.cos(t*1.57+.78),Y,12*math.sin(t*1.57+.78)),(8*math.cos(t*1.57+.78),Y+80,8*math.sin(t*1.57+.78)),1.8,STEEL)
    cyl(0,0,15,Y+80,Y+104,(150,120,96),14);cyl(0,0,9,Y+104,Y+110,(120,96,80),14)
def tree():
    k_=random.uniform(.8,1.25);cyl(0,0,.8,Y,Y+10*k_,(96,78,60),5)
    for a_,b_,r_ in((8,14,5.5),(12,21,8),(19,26,5.5)): cyl(0,0,r_*k_,Y+a_*k_,Y+b_*k_,(66+int(14*k_),100,54),7)
def tank14():
    tank(0,0,24,34)
    for t in range(12): a_=t*.28+.4;B3(26*math.cos(a_),26*math.sin(a_),4,4,Y+t*2.8,Y+t*2.8+.6,YEL)
TY=lambda: [cyl(0,0,4,Y+l*2.2,Y+l*2.2+2,(26,26,30),9) for l in range(random.choice((3,5,6)))]
D_=dict(Hall=lambda:hall(0,0,260,120,78,RUST,drive=True,saw=8),Furnace=furnace,Chimney=lambda:(chimney(0,0,205),smoke(0,Y+208,0,9,8,.8)),Silos=silos,Tank=tank14,Columns=columns,Sphere=lambda:sphere(0,0,19),Cooling=cooling,
 Turbine=lambda:(hall(0,0,190,76,62,random.choice(((112,116,122),(104,92,88),(118,86,70),(96,104,110))),saw=6),[cyl(-50+i*50,0,6,Y+62,Y+90,(150,150,152)) for i in range(3)]),Workshop=lambda:hall(0,0,150,52,32,random.choice(((96,104,104),(120,90,74),(90,100,116))),lit=W2,saw=5),ScrapCrane=scrapc,
 Crusher=lambda:(B3(0,0,34,22,Y,Y+22,(196,150,44)),B3(0,0,26,14,Y+22,Y+23,BLK),rod((-18,Y+22,0),(-18,Y+36,0),3,STEEL),B3(-6,0,28,18,Y+34,Y+37,(150,110,40))),Stack=stack,Diner=diner,Truck=lambda:truck(0,0,0,random.choice(TC)),Pylon=lambda:pylon(0,0),YardCrane=ycrane,Coils=coils,Coal=coal,Water=water,Tree=tree,Mast=lambda:mast(0,0),Drift=drift,Fuel=fuel,
 Cube=lambda:[B3(-9+i*9.4,0,9,9,Y+l*7,Y+l*7+6.6,random.choice(JC)) for i in range(3) for l in range(2)],Tyres=TY,Pallets=lambda:[pallet(-9+i*9,-4+j*8,random.choice((4,6,8))) for i in range(3) for j in range(2)])
def pr1():
    for s_ in(-7,7): B3(0,s_,1.6,1.6,Y,Y+36,STEEL)
    B3(0,0,1.6,16,Y+28,Y+29.4,STEEL);lampdots([(0,Y+27,0)],W1,1.8)
def pr2():
    for x in(-34,34):
        for s_ in(-7,7): B3(x,s_,1.8,1.8,Y,Y+41,STEEL)
        B3(x,0,1.8,16,Y+28,Y+29.4,STEEL)
    for s_ in(-7,7): B3(0,s_,70,1.4,Y+38,Y+40,STEEL)

def loco(): B3(0,0,40,10,Y+1,Y+14,(186,64,44));B3(11,0,12,10.4,Y+14,Y+20,(186,64,44));B3(0,0,40.4,10.6,Y+8,Y+9.4,(236,226,196))
def wagon(): B3(0,0,37,10,Y+1,Y+15,(120,66,48));B3(0,0,33,8,Y+15,Y+17,(60,44,40))
def lampp(): B3(0,0,1,1,Y,Y+27,DARK_);B3(0,-5,2,9,Y+27,Y+28,W1)
def pipes(L_,fn):
    fn()
    for o,c_,w_ in((-5,(150,150,152),2.6),(-1.5,(168,120,60),2),(1.8,(96,130,140),2.6),(5,(150,66,52),2)): rod((-L_/2,Y+31,o),(L_/2,Y+31,o),w_,c_)
MD=dict(Tekko_Hall=lambda:at(0,0,90,D_['Hall']),Tekko_Furnace=furnace,Tekko_Chimney=D_['Chimney'],Tekko_Silos=silos,Tekko_Turbine=D_['Turbine'],Tekko_PipeRack_V1=lambda:pipes(34,pr1),Tekko_PipeRack_V2=lambda:pipes(72,pr2),Tekko_Train_V1=loco,Tekko_Train_V2=wagon,Streetlight_Single=lampp,Tekko_Tank=tank14,Tekko_Columns=columns,Tekko_Sphere=D_['Sphere'],Tekko_CoolingTower=cooling,Tekko_Workshop=D_['Workshop'],Tekko_ScrapCrane=scrapc,Tekko_Crusher=D_['Crusher'],Tekko_Pylon=D_['Pylon'],Zelkova_Tree_V3=tree,Tekko_CarStack_V1=lambda:[car(0,0,.1*l,JC[(l*3)%7],Y+l*4.6,True) for l in range(2)],Tekko_CarStack_V2=lambda:[car(0,0,.1*l,JC[(l*3+1)%7],Y+l*4.6,True) for l in range(3)],Tekko_CarStack_V3=lambda:[car(0,0,.1*l,JC[(l*2+3)%7],Y+l*4.6,True) for l in range(4)],Tekko_CarStack_V4=lambda:B3(0,0,9,9,Y,Y+6.7,random.choice(JC)))
for q in open('/home/claude/rb/t/tk.txt'):
    q=q.rstrip('\n').split('\t')
    if q[0]=='P':
        n=q[2];v=list(map(float,q[3:]))
        if n in('Smoke','Glow','RoomsFar'): continue
        col=tuple(v[15:]);neon=n in('PoolGlow','Bulb','CraneCabinLight','HutWindow','Floodlight')
        boxf(v[:3],v[3:6],v[6:9],v[9:12],v[12:15],W1 if neon else tuple(min(255,c_+20) for c_ in col),.4 if n=='FenceMesh' else 1)
    elif q[0]=='B':
        n=q[1].replace('_Red','').replace('_Green','')
        if n not in MD: print('no draw',n);continue
        x,y,z,fx,fz=map(float,q[2:7]);m0=len(F);at(x,z,-math.degrees(math.atan2(-fx,-fz)),MD[n]);dv=np.array([0,y-15,0])
        for w_ in range(m0,len(F)): a_=F[w_];F[w_]=([p+dv for p in a_[0]],a_[1],a_[2],a_[3])
sys.path.insert(0,'/home/claude/mid')
import base as BB
g_=BB.gy
YC=set()
for z0,xa,xb in json.load(open(D+'tekko.json'))['yard'].get('3',[]):
    for x in range(xa,xb,4): YC.add((x,z0))
RU=unary_union([l.buffer(r_['width']/2) for r_,l in BB.rd if r_['mode']=='ground' and l.distance(Point(-4000,3400))<1100]);from shapely.prepared import prep;PR=prep(RU);WK=prep(RU.buffer(12))
c0=8
for ax in range(-4750,-3150,c0):
    for az in range(2900,3960,c0):
        p=Point(ax+4,az+4);col=(46,48,56) if PR.contains(p) else (128,124,118) if WK.contains(p) else (112,104,96) if (ax,az) in YC else (74,88,56)
        F.append(([np.array([ax,g_(ax,az),az]),np.array([ax+c0,g_(ax+c0,az),az]),np.array([ax+c0,g_(ax+c0,az+c0),az+c0]),np.array([ax,g_(ax,az+c0),az+c0])],np.array([0,1.,0]),col,1))
i0=post.index('from ramp0 import rd');i1=post.index('for pts,n,col,al in F:');post=post[:i0]+post[i1:]
f,r,u,k=CAM;exec(post)

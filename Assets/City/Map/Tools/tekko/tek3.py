import sys,math,random
src=open('/home/claude/rb/t/rm.py').read().replace("t/mo.txt","/dev/null")
a=src.index("SS=2;NW");pre,post=src[:a],src[a:]
exec(pre);CAM=(f,r,u,k)
random.seed(3);Y=15.
def move(m,dx,dz):
    d_=np.array([dx,0,dz],float)
    for n_ in range(m,len(F)):
        a_=F[n_];F[n_]=([p+d_ for p in a_[0]],a_[1],a_[2],a_[3])
W1,W2,COOL=(255,205,130),(255,150,70),(255,90,70);HOT=(255,120,30);GREEN=(190,235,215)
GL={W1,W2,COOL,HOT,GREEN}
post=post.replace("'t/z'","'/home/claude/rb/t/z'").replace("glow=col==(150,205,255)","glow=col in GL").replace("Point(-20,1330))<600","Point(-3600,2920))<1500").replace("range(-900,900,100)","range(-5200,-1800,100)").replace("np.arange(-900,900,100)","np.arange(-5200,-1800,100)").replace("np.arange(600,2100,100)","np.arange(1900,3900,100)").replace(",17.6,az",",14.9,az").replace("18.0,zz","15.2,zz").replace("(104,102,104)","(84,80,78)")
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
# NW steelworks
hall(-4120,2745,260,120,78,RUST,drive=True,saw=8)
x,z=-3890,2735
cyl(x,z,34,Y,Y+22,(96,78,70));cyl(x,z,27,Y+22,Y+70,(112,70,54));cyl(x,z,20,Y+70,Y+120,(120,76,58));cyl(x,z,9,Y+120,Y+158,(90,84,82));cyl(x,z,35,Y+8,Y+10,HOT)
for i in range(1,8): cyl(x,z,30 if i<4 else 23,Y+i*17,Y+i*17+1.2,(80,80,86));lampdots([(x+(31 if i<4 else 24)*math.cos(t),Y+i*17+4,z+(31 if i<4 else 24)*math.sin(t)) for t in np.arange(.2,6.2,.9)],W1,1.8)
rod((-3995,Y+82,2745),(x-6,Y+140,z),9,(96,92,92))
for i in range(3): cyl(-3835+i*24,2790,10,Y,Y+92,(140,136,130));cyl(-3835+i*24,2790,10.5,Y+92,Y+98,(96,92,92));lampdots([(-3835+i*24,Y+101,2790)],COOL,2.4)
for i in range(3): chimney(-3835+i*42,2705,205)
for p in((-4215,2860,20,16),(-4165,2866,15,12),(-4110,2858,22,18)):
    for i in range(5): cyl(p[0],p[1],p[2]*(1-i/5),Y+p[3]*i/5,Y+p[3]*(i+1)/5,(44,42,44))
# NE refinery
_m=len(F)
for i in range(4):
    for j in range(2): tank(-3640+i*62,2715+j*72,24,32)

move(_m,0,317)
for i in range(3):
    for j in range(2): tank(-3390+i*68,3032+j*72,24,32)
for i,(h,r) in enumerate(((120,8),(88,10),(146,7),(100,9),(128,8),(76,11))): column(-3390+i*30,2730+(i%2)*34,r,h)
for i in range(3): sphere(-3370+i*52,2832,19)
rack(-3420,2700,-3190,2700);rack(-3420,2795,-3190,2795);rack(-3420,2700,-3420,2795)
fx,fz=-3200,2850;rod((fx,Y,fz),(fx,Y+170,fz),4,(150,60,50));cyl(fx,fz,4,Y+170,Y+178,HOT,8);cyl(fx,fz,6,Y+178,Y+190,(255,150,70),8);cyl(fx,fz,3,Y+190,Y+202,(255,205,130),8)
# pipes over the streets
rack(-3780,2860,-3660,2860,38);rack(-3590,2912,-3590,2966,40);rack(-3935,2912,-3935,2966,40)
# SW scrapyard with chop shop, D12
B3(-4191.7,3098.4,110,120,Y,Y+.6,(120,112,104));B3(-4165,3085,52,80,Y,Y+34,(120,52,44));B3(-4165,3126,50,1,Y+1,Y+15,W1)
_m=len(F)
JC=[(150,60,50),(70,96,130),(170,140,60),(120,124,128),(84,110,84),(160,96,50),(190,186,180)]
for i in range(7):
    for j in range(3):
        if (i,j) in((3,1),(4,1)): continue
        for l in range(random.choice((2,3,4,4))): car(-4085+i*30,3005+j*36,.1*random.uniform(-1,1)+(1.57 if j%2 else 0),random.choice(JC),Y+l*4.6,True)
for s in(-1,1): rod((-3868,Y,3040+s*30),(-3868,Y+60,3040+s*8),4,(210,160,50))
rod((-3868,Y+62,3090),(-3868,Y+62,2985),6,(210,160,50));rod((-3868,Y+60,3000),(-3868,Y+34,3000),1,(40,40,44));cyl(-3868,3000,8,Y+30,Y+34,(60,62,68));car(-3868,3000,.4,JC[0],Y+24,True)
hall(-3910,3118,150,52,30,(96,104,104),lit=W2,saw=5)
for x in range(-4110,-3770,26): B3(x,2978,25,1,Y,Y+14,(104,92,84) if x%4 else (124,84,60))

move(_m,-120,330)
_m=len(F)
# SE power station
for x in(-3610,-3490):
    for i in range(12):
        t=i/11;r=48*math.sqrt(1+((t-.72)/.62)**2)*.72;cyl(x,3068,r,Y+145*i/12,Y+145*(i+1)/12,(164,160,154),18)
    for t in np.arange(0,6.2,1.05): lampdots([(x+42*math.cos(t),Y+146,3068+42*math.sin(t))],COOL,2.4)
hall(-3330,3095,190,76,58,(112,116,122),saw=6)
for i in range(6):
    B3(-3400+i*32,3012,9,9,Y,Y+12,(110,116,120));rod((-3400+i*32,Y,3030),(-3400+i*32,Y+40,3030),2,STEEL);B3(-3400+i*32,3030,18,1.4,Y+36,Y+38,STEEL);lampdots([(-3400+i*32,Y+41,3030)],W1,1.8)

move(_m,40,335)
# truck park
B3(-2768,2985,600,150,Y,Y+.4,(66,66,72));B3(-2768,2760,600,130,Y,Y+.4,(66,66,72))
for i in range(11):
    truck(-3040+i*17,2780,1.57,random.choice(((190,60,50),(60,96,150),(210,206,198),(220,160,50),(70,120,100))))
hall(-2600,2762,200,80,40,(104,92,88),saw=6)
_m=len(F)
for r_ in(46,30):
    for t in np.arange(0,6.28,.12): boxf((-2600+r_*math.cos(t),Y+.55,2985+r_*math.sin(t)),(math.sin(t),0,-math.cos(t)),(0,1,0),(math.cos(t),0,math.sin(t)),(r_*.13,.1,1.4),(30,30,32))
B3(-2900,2985,80,44,Y+20,Y+23,(200,196,188));B3(-2900,2985,78,42,Y+19.4,Y+20,W1)
for sx in(-30,30):
    for sz in(-14,14): B3(-2900+sx,2985+sz,2.4,2.4,Y,Y+20,STEEL)

move(_m,0,460)
# lamps and cars
for x in range(-4270,-3150,70):
    for z in(2905,2972): B3(x,z,1,1,Y,Y+24,DARK_);B3(x,z+(4 if z<2940 else -4),2,8,Y+24,Y+24.8,W1)
for c_ in((-4000,2948,0,(200,40,40)),(-3850,2932,math.pi,(230,230,232)),(-4120,2745,0,(235,175,40)),(-3700,2800,1.57,(60,130,220)),(-2593,3466,4.9,(230,230,232)),(-2523,3428,1.9,(200,40,40))): car(*c_)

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
# freight train on a siding through both northern blocks
B3(-3725,2888,1100,15,Y,Y+.7,(92,86,80))
for o in(-3,3): B3(-3725,2888+o,1100,.7,Y+.7,Y+1.5,(150,150,154))
for x in np.arange(-4270,-3180,9): B3(x,2888,2.6,12,Y+.6,Y+1,(74,56,44))
def bogie(x):
    for o in(-9,9): B3(x+o,2888,7,7.5,Y+1.5,Y+4.5,BLK)
for i in range(6):
    x=-4205+i*42;bogie(x);B3(x,2888,37,10,Y+5,Y+15,[(120,66,48),(80,84,92),(130,96,54)][i%3]);poly(box(x-17,2884,x+17,2892),Y+15,Y+17.5,(46,42,44) if i%2 else (150,96,60))
    for t in(-12,0,12): B3(x+t,2888,1.4,10.8,Y+5,Y+15,(60,52,50))
x=-3950;bogie(x);B3(x,2888,40,10,Y+4.5,Y+14,(186,64,44));B3(x+11,2888,12,10.4,Y+14,Y+20,(186,64,44));B3(x+17.4,2888,.5,8,Y+15,Y+18.6,W1);B3(x-8,2888,22,8,Y+14,Y+16.5,(70,70,76));B3(x,2888,40.4,10.6,Y+8,Y+9.4,(236,226,196));B3(x+20.4,2888,.5,7,Y+7,Y+8,W1)
for z_ in(2905,): B3(-3745,z_,1.4,1.4,Y,Y+14,STEEL);B3(-3745,z_,5,1,Y+11,Y+13,COOL)
_m=len(F)
# steelworks: steel yard with gantry crane, conveyors, catwalks, pipes
for sx in(-4240,-4060):
    for sz in(2812,2852): B3(sx,sz,4,4,Y,Y+44,YEL)
    B3(sx,2832,5,48,Y+44,Y+49,YEL)
for zz in(2812,2852): B3(-4150,zz,186,3.4,Y+44,Y+47.5,YEL)
B3(-4130,2832,7,46,Y+47,Y+51,(196,150,40));rod((-4130,Y+47,2832),(-4130,Y+20,2832),1,BLK);hcyl(-4130,Y+16,2832,5,9,(150,154,160),False)
for i in range(9):
    for j in range(2): hcyl(-4225+i*17,Y+5+j*8.6,2820+(j*0),5,9,(142,148,156) if (i+j)%3 else (124,92,70),False)
for i in range(5):
    for j in range(3): B3(-4150,2838+i*3,60,2.2,Y+1+j*3,Y+3.2+j*3,(120,82,62))

move(_m,190,225)
conveyor((-4110,Y+22,2866),(-3985,Y+66,2800));conveyor((-4215,Y+20,2866),(-4110,Y+22,2866))
B3(-3985,2795,26,26,Y+40,Y+80,(98,78,70));B3(-3985,2781.5,18,.6,Y+58,Y+70,W1)
for sx in(-3995,-3975): 
    for sz in(2785,2805): B3(sx,sz,2,2,Y,Y+40,STEEL)
for y_ in(24,50): rod((-3856,Y+y_,2735),(-3835,Y+y_+14,2790),7,(130,120,112));rod((-3990,Y+y_+8,2720),(-3922,Y+y_+8,2728),6,(140,98,70))
rail_(-4245,-3995,2806.5,Y+30);B3(-4120,2808,250,4,Y+29,Y+30,STEEL)
for x in range(-4240,-3995,12): lampdots([(x,Y+27.5,2809)],W1,1.4)
for i in range(4): pallet(-4040+i*11,2826);drums(-4035+i*24,2842,6)
forklift(-4052,2845,.4);forklift(-4075,2860,2.6)
for x,z_ in((-4060,2700),(-4060,2790),(-4180,2700),(-4180,2790)): rod((x,Y+66,z_),(x,Y+40,z_),1,BLK)
B3(-4120,2745,6,108,Y+64,Y+70,YEL);cyl(-4120,2768,9,Y+38,Y+54,(78,66,60));cyl(-4120,2768,7.6,Y+54,Y+54.8,HOT);rod((-4120,Y+66,2768),(-4120,Y+54,2768),1,BLK)
for s_ in(-1,1):
    B3(-4120,2745+s_*25,250,1.2,Y,Y+1.6,YEL)
    for t in range(-120,121,12): B3(-4120+t,2745+s_*25,6,1.4,Y+.3,Y+1.3,BLK)
    B3(-4120,2745+s_*50,240,8,Y+24,Y+25,STEEL);rail_(-4238,-4002,2745+s_*46,Y+25)
    for t in range(-110,111,24): lampdots([(-4120+t,Y+36,2745+s_*54)],W1,2)
    for t in range(-115,116,46): B3(-4120+t,2745+s_*54,3,3,Y,Y+76,(92,62,50))
for t in range(-120,121,40): B3(-4120+t,2745,3,114,Y+72,Y+77,(92,62,50));B3(-4120+t+8,2745,5,5,Y+69,Y+71,W1)
for i in range(3): smoke(-3835+i*42,Y+208,2705,9,11,.8)
smoke(-3890,Y+160,2735,8,7,.7,(170,130,110),.26)
# water tower
for t in range(4): rod((-3790+12*math.cos(t*1.57+.78),Y,2850+12*math.sin(t*1.57+.78)),(-3790+8*math.cos(t*1.57+.78),Y+80,2850+8*math.sin(t*1.57+.78)),1.8,STEEL)
cyl(-3790,2850,15,Y+80,Y+104,(150,120,96),14);cyl(-3790,2850,9,Y+104,Y+110,(120,96,80),14);lampdots([(-3790,Y+113,2850)],COOL,2.6)
# refinery: bund wall, stairs, ground pipes, coolers, control room, steam
for zz in(2682,2825): B3(-3548,zz,240,2,Y,Y+4,CONC)
_m=len(F)
for i in range(4):
    for j in range(2):
        cx_,cz_=-3640+i*62,2715+j*72
        for t in range(12): a_=t*.28+.4;B3(cx_+26*math.cos(a_),cz_+26*math.sin(a_),4,4,Y+t*2.7,Y+t*2.7+.6,YEL)
        for t in np.arange(0,6.28,.52): B3(cx_+23.5*math.cos(t),cz_+23.5*math.sin(t),.5,.5,Y+32,Y+35.6,YEL)
        rod((cx_,Y+3,cz_+24),(cx_,Y+3,2751),2,(150,66,52))
for o,c_ in((0,(150,66,52)),(4,(168,120,60)),(8,(96,130,140))): rod((-3670,Y+3,2747+o),(-3430,Y+3,2747+o),2.2,c_)

move(_m,0,317)
for i in range(6):
    x,z_=-3390+i*30,2730+(i%2)*34;rod((x+9,Y+20,z_),(x+21,Y+44,z_+(17 if i%2==0 else -17)),2.4,(150,150,152));rod((x-9,Y+10,z_),(x-9,Y+70,z_),2,(168,120,60))
    for yy in range(0,72,4): B3(x,z_+11,3,.6,Y+yy,Y+yy+.5,YEL)
for i in range(4): B3(-3400+i*26,2690,22,14,Y+14,Y+20,(130,136,140));cyl(-3400+i*26,2690,5,Y+20,Y+22,BLK);[B3(-3400+i*26+a_,2690+b_,1,1,Y,Y+14,STEEL) for a_ in(-9,9) for b_ in(-5,5)]
B3(-3225,2760,46,60,Y,Y+20,(170,164,150));B3(-3225,2790.4,38,.5,Y+8,Y+15,GREEN);B3(-3248.4,2760,.5,48,Y+8,Y+15,GREEN);B3(-3225,2760,50,64,Y+20,Y+21.4,(90,94,100))
smoke(-3330,Y+148,2730,5,6,.8,(200,204,212),.3);smoke(-3270,Y+130,2764,4,5,.8,(200,204,212),.3)
for i in range(5): drums(-3300+i*18,2866,6)
_m=len(F)
# power station: steam, pylons, wires, transformers
for x in(-3610,-3490): smoke(x,Y+150,3068,30,8,.55,(196,200,210),.3)

move(_m,40,335)
PY_=[(-3300,3560),(-3120,3380),(-2850,3560)]
for p_ in PY_: pylon(*p_)
wires(PY_[0],PY_[1]);wires(PY_[1],PY_[2]);
_m=len(F)
for i in range(6): [cyl(-3400+i*32+a_,3012,1.1,Y+12,Y+19,(170,110,80),6) for a_ in(-3,0,3)]
for i in range(3): cyl(-3390+i*60,3095,8,Y+58,Y+92,(150,150,152));lampdots([(-3390+i*60,Y+95,3095)],COOL,2.4)
rod((-3445,Y+14,3090),(-3425,Y+14,3090),12,(150,146,140))

move(_m,40,335)
_m=len(F)
# scrapyard: crushed cubes, crusher, tyres, transporter as jump, workshop with open doors, fire barrels
for i in range(7):
    for l in range(3-(i%3==0)): B3(-4100+i*10,3143,9,9,Y+l*7,Y+l*7+6.6,[(150,60,50),(70,96,130),(170,140,60),(120,124,128),(84,110,84),(160,96,50),(190,186,180)][(i*2+l)%7])
B3(-3800,3052,34,22,Y,Y+22,(196,150,44));B3(-3800,3052,26,14,Y+22,Y+23,BLK);B3(-3800,3040.7,24,.6,Y+4,Y+18,BLK);[B3(-3812+i*6,3040.4,3,.5,Y+18.5,Y+21,BLK if i%2 else YEL) for i in range(5)];rod((-3820,Y+22,3052),(-3820,Y+36,3052),3,STEEL);B3(-3808,3052,28,18,Y+34,Y+37,(150,110,40))
for (x,z_) in((-3845,3078),(-3835,3088),(-3853,3090),(-4120,2990),(-4110,2996)):
    for l in range(random.choice((3,5,6))): cyl(x+random.uniform(-.6,.6),z_,4,Y+l*2.2,Y+l*2.2+2,(26,26,30),10)
for x in(-3950,-3910,-3870):
    B3(x,3091.6,22,1,Y,Y+20,(255,205,130));B3(x,3091,24,.6,Y+20,Y+22,(60,64,70))
car(-3950,3084,1.57,(200,40,40));B3(-3910,3090.8,46,1,Y+24,Y+31,(180,60,50));B3(-3910,3090,40,.6,Y+25.4,Y+29.6,(255,150,70))
rod((-4010,Y+2,3098),(-3975,Y+15,3098),1.6,YEL);boxf((-3992,Y+8,3098),(.93,.36,0),(-.36,.93,0),(0,0,1),(40,1,16),(120,124,130));B3(-3966,3098,18,16,Y+4,Y+15.5,(186,64,44))
for x,z_ in((-4030,3085),(-3895,3020)): drum(x,z_,(110,60,44));cyl(x,z_,1.6,Y+4.6,Y+7.5,HOT,6);cyl(x,z_,1,Y+7.5,Y+10,(255,205,130),6)
mast(-4115,3060);mast(-3790,2990)

move(_m,-120,330)
_m=len(F)
# truck park: diner with a lit sign, truck wash, forklifts, masts, tyre walls round the drift pad
B3(-2720,3050,70,30,Y,Y+15,(176,170,160));B3(-2720,3034.6,60,.6,Y+4,Y+12,W1);B3(-2720,3050,76,36,Y+15,Y+16.4,(180,60,50));B3(-2720,3031.6,76,.6,Y+13.6,Y+14.4,W2)
B3(-2768,3022,2,2,Y,Y+40,STEEL);B3(-2768,3022,26,2,Y+30,Y+42,(180,60,50));B3(-2768,3020.8,21,.6,Y+32.5,Y+39.5,W1)
for i in range(5): truck(-2850+i*17,2782,1.57,random.choice(((190,60,50),(60,96,150),(210,206,198))))
for t in np.arange(0,6.28,.115):
    if not(1.2<t<1.7 or 4.4<t<4.9):
        x,z_=-2600+78*math.cos(t),2985+60*math.sin(t);cyl(x,z_,3.4,Y+.4,Y+4.6,(200,60,50) if int(t/.115)%4<2 else (214,210,204),8)
for x,z_ in((-2690,2925),(-2510,2925),(-2510,3045),(-2850,2930),(-3040,2930),(-2700,2830)): mast(x,z_)
for i in range(4): pallet(-2690+i*11,2812,6);pallet(-2690+i*11,2820,8)
forklift(-2640,2816,.2);forklift(-2720,2818,2.2);forklift(-2560,2816,1.2)

move(_m,40,460)
for i in range(16):
    for j in range(4):
        if (i,j) in((4,1),(4,2),(2,2)) or i>=7 and j<3: continue
        for l in range(random.choice((2,3,3,4))): car(-4385+i*40,3262+j*62+(i%2)*14,random.uniform(-.2,.2)+(1.57 if (i+j)%2 else 0),random.choice(JC),Y+l*4.6,True)
for i,(h,r) in enumerate(((110,9),(134,7),(92,10))): column(-3640+i*34,2730+(i%2)*30,r,h)
for i in range(3): sphere(-3640+i*56,2835,19)
rack(-3660,2690,-3430,2690);rack(-3440,2780,-3190,2780,24)
hall(-3000,2985,150,80,40,(110,104,98),saw=5)
for i in range(16): truck(-2880+i*24,2950,1.57,random.choice(((190,60,50),(60,96,150),(210,206,198),(220,160,50))));truck(-2880+i*24,3030,-1.57,random.choice(((190,60,50),(60,96,150),(210,206,198),(70,120,100))))
# two new streets
B3(-3716,3408,44,390,Y+.1,Y+.5,(46,48,56));B3(-2822,3385,44,430,Y+.1,Y+.5,(46,48,56))
for x in range(3180,3590,16): B3(-2822,x,.8,8,Y+.5,Y+.6,(220,220,214))
for z_ in range(3220,3590,16): B3(-3716,z_,.8,8,Y+.5,Y+.6,(220,220,214))
B3(-4192,3098,1,1,Y,Y+1,CONC)
B3(-2560,3445,520,220,Y,Y+.35,(66,66,72))
# fences, gates, clutter by the main street
fence(-4270,2904,-3760,2904,((-4085,-4035),(-3975,-3945)));fence(-3680,2904,-3180,2904,((-3560,-3500),));fence(-3680,2978,-3180,2978,((-3460,-3400),))
gate(-4050,2903);gate(-3520,2903);gate(-3420,2979)
for x in range(-4240,-3180,95): drums(x,2897,3)
for i in range(9): B3(-4225+i*9,2966,8,2.6,Y,Y+3.6,(RED if i%2 else (210,206,198)))
for x in(-3760,-3684):
    for t in range(8): B3(x,2920+t*5.4,9,2.6,Y+.32,Y+.42,(220,220,214))
f,r,u,k=CAM;exec(post)

import sys,math,random
src=open('/home/claude/rb/t/rm.py').read().replace("t/mo.txt","/dev/null")
a=src.index("SS=2;NW");pre,post=src[:a],src[a:]
exec(pre);CAM=(f,r,u,k)
random.seed(3);Y=15.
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
        B3(x,z-d*.27,w*.8,7,Y+.3,Y+1.4,HOT);B3(x,z+d*.27,w*.8,7,Y+.3,Y+1.4,HOT)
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
for i in range(4):
    for j in range(2): tank(-3640+i*62,2715+j*72,24,32)
for i,(h,r) in enumerate(((120,8),(88,10),(146,7),(100,9),(128,8),(76,11))): column(-3390+i*30,2730+(i%2)*34,r,h)
for i in range(3): sphere(-3370+i*52,2832,19)
rack(-3420,2700,-3190,2700);rack(-3420,2795,-3190,2795);rack(-3420,2700,-3420,2795)
fx,fz=-3200,2850;rod((fx,Y,fz),(fx,Y+170,fz),4,(150,60,50));cyl(fx,fz,4,Y+170,Y+178,HOT,8);cyl(fx,fz,6,Y+178,Y+190,(255,150,70),8);cyl(fx,fz,3,Y+190,Y+202,(255,205,130),8)
# pipes over the streets
rack(-3780,2860,-3660,2860,38);rack(-3560,2880,-3560,3010,38);rack(-3960,2870,-3960,3010,38)
# SW scrapyard with chop shop, D12
B3(-4191.7,3098.4,110,120,Y,Y+.6,(120,112,104));B3(-4165,3085,52,80,Y,Y+34,(120,52,44));B3(-4165,3126,50,1,Y+1,Y+15,W1)
JC=[(150,60,50),(70,96,130),(170,140,60),(120,124,128),(84,110,84),(160,96,50),(190,186,180)]
for i in range(7):
    for j in range(3):
        if (i,j) in((3,1),(4,1)): continue
        for l in range(random.choice((2,3,4,4))): car(-4085+i*30,3005+j*36,.1*random.uniform(-1,1)+(1.57 if j%2 else 0),random.choice(JC),Y+l*4.6,True)
for s in(-1,1): rod((-3868,Y,3040+s*30),(-3868,Y+60,3040+s*8),4,(210,160,50))
rod((-3868,Y+62,3090),(-3868,Y+62,2985),6,(210,160,50));rod((-3868,Y+60,3000),(-3868,Y+34,3000),1,(40,40,44));cyl(-3868,3000,8,Y+30,Y+34,(60,62,68));car(-3868,3000,.4,JC[0],Y+24,True)
hall(-3910,3118,150,52,30,(96,104,104),lit=W2,saw=5)
for x in range(-4110,-3770,26): B3(x,2978,25,1,Y,Y+14,(104,92,84) if x%4 else (124,84,60))
# SE power station
for x in(-3610,-3490):
    for i in range(12):
        t=i/11;r=48*math.sqrt(1+((t-.72)/.62)**2)*.72;cyl(x,3068,r,Y+145*i/12,Y+145*(i+1)/12,(164,160,154),18)
    for t in np.arange(0,6.2,1.05): lampdots([(x+42*math.cos(t),Y+146,3068+42*math.sin(t))],COOL,2.4)
hall(-3330,3095,190,76,58,(112,116,122),saw=6)
for i in range(6):
    B3(-3400+i*32,3012,9,9,Y,Y+12,(110,116,120));rod((-3400+i*32,Y,3030),(-3400+i*32,Y+40,3030),2,STEEL);B3(-3400+i*32,3030,18,1.4,Y+36,Y+38,STEEL);lampdots([(-3400+i*32,Y+41,3030)],W1,1.8)
# truck park
B3(-2768,2985,600,150,Y,Y+.4,(66,66,72));B3(-2768,2760,600,130,Y,Y+.4,(66,66,72))
for i in range(11):
    truck(-3040+i*17,2780,1.57,random.choice(((190,60,50),(60,96,150),(210,206,198),(220,160,50),(70,120,100))))
hall(-2600,2762,200,80,40,(104,92,88),saw=6)
for r_ in(60,40):
    for t in np.arange(0,6.28,.12): boxf((-2620+r_*math.cos(t),Y+.55,2990+r_*math.sin(t)),(math.sin(t),0,-math.cos(t)),(0,1,0),(math.cos(t),0,math.sin(t)),(r_*.13,.1,1.4),(30,30,32))
B3(-2900,2985,80,44,Y+20,Y+23,(200,196,188));B3(-2900,2985,78,42,Y+19.4,Y+20,W1)
for sx in(-30,30):
    for sz in(-14,14): B3(-2900+sx,2985+sz,2.4,2.4,Y,Y+20,STEEL)
# lamps and cars
for x in range(-4270,-3150,70):
    for z in(2905,2972): B3(x,z,1,1,Y,Y+24,DARK_);B3(x,z+(4 if z<2940 else -4),2,8,Y+24,Y+24.8,W1)
for c_ in((-4000,2948,0,(200,40,40)),(-3850,2932,math.pi,(230,230,232)),(-4120,2745,0,(235,175,40)),(-3700,2800,1.57,(60,130,220)),(-2640,2935,.9,(230,230,232)),(-2590,3040,3.6,(200,40,40))): car(*c_)
f,r,u,k=CAM;exec(post)

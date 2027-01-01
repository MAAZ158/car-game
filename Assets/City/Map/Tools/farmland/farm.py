# Old farm buildings in studs (exported in metres): every part has one picture, laid on by size: 8 studs a tile. Boards run along u.
from corn import *
OUT2='/home/claude/farm/build/';os.makedirs(OUT2,exist_ok=True)
def put(n,a): Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).save(OUT2+n)
def nm(h,k=6): gy_,gx_=np.gradient(h*k);n=np.dstack([-gx_,gy_,np.ones_like(h)]);return n/np.linalg.norm(n,axis=2,keepdims=True)*.5+.5
def boards(name,n,base,var,paint,peel,seed,gap=.018):
    N=1024;v,u=np.mgrid[0:N,0:N]/N;b=(v*n).astype(int);f=(v*n)%1;r=np.random.default_rng(seed);tone=r.normal(0,1,n)[b];sh=r.integers(0,N,n)
    g=nz(N,N,1.1,120,seed)*.5+nz(N,N,3,60,seed+1)*.5;g=np.take_along_axis(g,(np.arange(N)[None]+sh[b[:,0]][:,None])%N,1)
    edge=np.clip(np.minimum(f,1-f)/gap,0,1);seam=np.ones((N,N))
    for k in range(n): x=int(r.integers(N));seam[b[:,0]==k,max(0,x-2):x+2]=.25
    wood=np.array(base)*(1+var*tone[...,None]+.13*g[...,None]);st=nz(N,N,90,14,seed+2);wood*=(1-.16*np.clip(st,0,2))[...,None]
    c=wood;h=.5+.06*g+.03*tone
    if paint is not None:
        m=np.clip((nz(N,N,5,46,seed+3)*.7+nz(N,N,26,40,seed+4)*.8+.5*g-peel)*2.4,0,1)*1.;p=np.array(paint)*(1+.03*tone[...,None]+.035*g[...,None])*(1-.10*np.clip(st,0,2))[...,None];c=p*(1-m[...,None])+wood*m[...,None];h=h+.05*(1-m)
    d=(edge*.8+.2)*seam;c=c*(.35+.65*d)[...,None];h=h*(.5+.5*d);put(name+'.png',c);put(name+'_Normal.png',nm(h));put(name+'_Rough.png',.82+.06*g-(.14*(1-m) if paint is not None else 0))
boards('Farm_Wood',12,(.43,.385,.33),.10,None,0,51);boards('Farm_Paint',14,(.40,.35,.29),.09,(.80,.775,.70),2.0,52);boards('Farm_Red',10,(.40,.35,.30),.10,(.385,.185,.14),1.05,53)
N=1024;v,u=np.mgrid[0:N,0:N]/N;w=np.sin(u*2*np.pi*12);rust=np.clip((nz(N,N,40,12,54)*.7+nz(N,N,14,14,55)*.6-.55)*1.6,0,1);c=np.array((.52,.53,.52))*(1+.09*w+.04*nz(N,N,60,3,56))[...,None];c=c*(1-rust[...,None])+np.array((.42,.245,.145))*(1+.10*nz(N,N,5,5,57))[...,None]*rust[...,None];ln=np.exp(-(((v*4)%1)/.012)**2);c*=(1-.4*ln)[...,None];put('Farm_Tin.png',c);put('Farm_Tin_Normal.png',nm(.5+.3*w*.5,9));put('Farm_Tin_Rough.png',.5+.4*rust)
r=np.random.default_rng(58);s=nz(N,N,1.2,26,59)*.6+nz(N,N,2,12,60)*.5;c=np.array((.60,.49,.275))*(1+.17*s)[...,None];put('Farm_Straw.png',c);put('Farm_Straw_Normal.png',nm(.5+.1*s,5));put('Farm_Straw_Rough.png',np.full((N,N),.95))
T8=8.
class P(Mesh):
    def quad(s,a,b,c,d,up=False,rot=False):
        a,b,c,d=[np.array(q,float) for q in(a,b,c,d)];n=np.cross(b-a,d-a);n/=np.linalg.norm(n) or 1;k=len(s.v);ux=(b-a)/np.linalg.norm(b-a);vy=np.cross(n,ux)
        for q in(a,b,c,d):
            p=(float(q@ux)/T8,float(q@vy)/T8);s.v.append(q);s.n.append(n);s.t.append(p[::-1] if rot else p)
        s.f+=[(k,k+1,k+2),(k,k+2,k+3)]
    def tri(s,a,b,c,rot=False):
        k=len(s.v);a,b,c=[np.array(q,float) for q in(a,b,c)];n=np.cross(b-a,c-a);n/=np.linalg.norm(n);ux=(b-a)/np.linalg.norm(b-a);vy=np.cross(n,ux)
        for q in(a,b,c): p=(float(q@ux)/T8,float(q@vy)/T8);s.v.append(q);s.n.append(n);s.t.append(p[::-1] if rot else p)
        s.f.append((k,k+1,k+2))
    def box(s,x0,x1,y0,y1,z0,z1,rot=False,skip=''):
        v=lambda a,b,c:(x1 if a else x0,y1 if b else y0,z1 if c else z0)
        for nme,q in dict(f=((0,0,0),(1,0,0),(1,0,1),(0,0,1)),b=((1,1,0),(0,1,0),(0,1,1),(1,1,1)),l=((0,1,0),(0,0,0),(0,0,1),(0,1,1)),r=((1,0,0),(1,1,0),(1,1,1),(1,0,1)),t=((0,0,1),(1,0,1),(1,1,1),(0,1,1)),u=((0,1,0),(1,1,0),(1,0,0),(0,0,0))).items():
            if nme not in skip: s.quad(*[v(*k) for k in q],rot=rot and nme in 'fblr')
    def beam(s,a,b,w,t=None):
        a,b=np.array(a,float),np.array(b,float);d=(b-a)/np.linalg.norm(b-a);x=np.cross(d,(0,0,1.) if abs(d[2])<.95 else (1.,0,0));x/=np.linalg.norm(x);y=np.cross(x,d);t=t or w;x=x*w/2;y=y*t/2;c=[x+y,-x+y,-x-y,x-y]
        for i in range(4): s.quad(a+c[i],b+c[i],b+c[(i+1)%4],a+c[(i+1)%4])
        s.quad(a+c[0],a+c[1],a+c[2],a+c[3]);s.quad(b+c[3],b+c[2],b+c[1],b+c[0])
    def slab(s,a,b,c,d,t): # a roof face with thickness t, corners counter clockwise from above
        a,b,c,d=[np.array(q,float) for q in(a,b,c,d)];n=np.cross(b-a,d-a);n/=np.linalg.norm(n);e=n*t;s.quad(a+e,b+e,c+e,d+e,rot=True);s.quad(d,c,b,a);[s.quad(p,q,q+e,p+e) for p,q in((a,b),(b,c),(c,d),(d,a))]
MD={}
def window(p,tr,gl,x,y,z,w,h,ax,sg): # opening on a wall: ax 'y' = wall looks to -y/+y (sg), ax 'x' likewise
    if ax=='y':
        tr.box(x-w/2-.35,x+w/2+.35,min(y,y+sg*.3),max(y,y+sg*.3),z-.4,z,);tr.box(x-w/2-.35,x+w/2+.35,min(y,y+sg*.35),max(y,y+sg*.35),z+h,z+h+.45)
        for s in(-1,0,1): hw=.18 if s else .09;c=x+s*(w/2+.15 if s else 0);tr.box(c-hw,c+hw,min(y,y+sg*.22),max(y,y+sg*.22),z,z+h)
        tr.box(x-w/2,x+w/2,min(y,y+sg*.2),max(y,y+sg*.2),z+h*.5-.1,z+h*.5+.1);gl.box(x-w/2,x+w/2,min(y,y+sg*.08),max(y,y+sg*.08),z,z+h)
    else:
        tr.box(min(x,x+sg*.3),max(x,x+sg*.3),y-w/2-.35,y+w/2+.35,z-.4,z);tr.box(min(x,x+sg*.35),max(x,x+sg*.35),y-w/2-.35,y+w/2+.35,z+h,z+h+.45)
        for s in(-1,0,1): hw=.18 if s else .09;c=y+s*(w/2+.15 if s else 0);tr.box(min(x,x+sg*.22),max(x,x+sg*.22),c-hw,c+hw,z,z+h)
        tr.box(min(x,x+sg*.2),max(x,x+sg*.2),y-w/2,y+w/2,z+h*.5-.1,z+h*.5+.1);gl.box(min(x,x+sg*.08),max(x,x+sg*.08),y-w/2,y+w/2,z,z+h)
def house():
    W,TRM,RF,GL,LT,ST,DK=[P() for _ in range(7)];hx,hy=18,13;z0,z1=2.4,24;rz=35
    ST.box(-hx+.3,hx-.3,-hy+.3,hy-.3,-3,z0);W.box(-hx,hx,-hy,hy,z0,z1,skip='tu')
    for s in(-1,1): a,b,c=(s*hx,-hy,z1),(s*hx,hy,z1),(s*hx,0,rz);W.tri(*((a,b,c) if s>0 else (b,a,c)))
    o=2.2;k=(rz-z1)/hy;ye=hy+1.6;ze=z1-1.6*k
    RF.slab((-hx-o,-ye,ze),(hx+o,-ye,ze),(hx+o,0,rz),(-hx-o,0,rz),.5);RF.slab((hx+o,ye,ze),(-hx-o,ye,ze),(-hx-o,0,rz),(hx+o,0,rz),.5)
    for s in(-1,1): TRM.beam((s*(hx+o),-ye,ze-.2),(s*(hx+o),0,rz-.2),.35,1.0);TRM.beam((s*(hx+o),ye,ze-.2),(s*(hx+o),0,rz-.2),.35,1.0)
    for x in(-hx,hx):
        for y in(-hy,hy): TRM.box(x-.45,x+.45,y-.45,y+.45,z0,z1)
    TRM.box(-hx-.15,hx+.15,-hy-.15,hy+.15,z0-.1,z0+.6,skip='tu');TRM.box(-hx-.2,hx+.2,-hy-.2,hy+.2,z1-.9,z1,skip='tu')
    # front gable over the door
    gx=6.5;gz=31.5;yk=-hy-.9;W.tri((-gx,yk,z1),(gx,yk,z1),(0,yk,gz));W.quad((-gx,yk,z1-1.5),(gx,yk,z1-1.5),(gx,yk,z1),(-gx,yk,z1));yb=-hy+(gz-z1)/k
    RF.slab((-gx-1.3,yk-1,z1-1.5),(0,yk-1,gz),(0,yb+.5,gz),(-gx-1.3,yb-6,z1-1.5),.45);RF.slab((0,yk-1,gz),(gx+1.3,yk-1,z1-1.5),(gx+1.3,yb-6,z1-1.5),(0,yb+.5,gz),.45)
    # porch round the front and the right side
    py=-hy-9;DK.box(-hx,hx+8.5,py,-hy,z0-.6,z0);DK.box(hx,hx+8.5,-hy,hy-5,z0-.6,z0);ST.box(-hx+.5,hx+8,py+.5,-hy,-3,z0-.6);ST.box(hx,hx+8,-hy,hy-5.5,-3,z0-.6);pz=12.6
    RF.slab((-hx-1,py-1,pz),(hx+9.5,py-1,pz),(hx,-hy,pz+3),(-hx-1,-hy,pz+3),.4);RF.slab((hx+9.5,py-1,pz),(hx+9.5,hy-4,pz),(hx,hy-4,pz+3),(hx,-hy,pz+3),.4);TRM.box(-hx-.5,hx+9,py-.1,py+.5,pz-1.1,pz-.1);TRM.box(hx+8.2,hx+8.8,py,hy-4.6,pz-1.1,pz-.1)
    ps=[(x,py+.5) for x in np.linspace(-hx+.5,hx+8,7)]+[(hx+8,y) for y in np.linspace(py+.5,hy-5.5,5)[1:]]
    for x,y in ps: TRM.box(x-.35,x+.35,y-.35,y+.35,z0,pz-1);TRM.box(x-.55,x+.55,y-.55,y+.55,z0,z0+.5)
    for (a,b),(c,d) in list(zip(ps[:6],ps[1:7]))+list(zip(ps[6:],ps[7:])):
        if abs((a+c)/2)<4.5 and b==d: continue
        TRM.beam((a,b,z0+3),(c,d,z0+3),.3);TRM.beam((a,b,z0+.7),(c,d,z0+.7),.25);n=7
        for i in range(1,n): u_=i/n;TRM.beam((a+(c-a)*u_,b+(d-b)*u_,z0+.7),(a+(c-a)*u_,b+(d-b)*u_,z0+3),.14)
    for i in range(3): DK.box(-3.4,3.4,py-1.2*(i+1),py-1.2*i,-.6,z0-.6-.6*i-.2)
    for x in(-12.5,-6.2,6.2,12.5): window(W,TRM,LT if x in(-12.5,6.2) else GL,x,-hy,5.2,3.2,5.6,'y',-1)
    for x in(-12.5,12.5): window(W,TRM,GL if x<0 else LT,x,-hy,16,3.0,5.2,'y',-1)
    window(W,TRM,GL,0,yk,23.6,2.4,3.6,'y',-1);window(W,TRM,GL,0,-hy,15.4,3,5.2,'y',-1)
    for y in(-6.5,6): window(W,TRM,GL,-hx,y,5.2,3.2,5.6,'x',-1);window(W,TRM,LT if y<0 else GL,hx,y,5.2,3.2,5.6,'x',1);window(W,TRM,GL,-hx,y,16,3,5.2,'x',-1);window(W,TRM,GL,hx,y,16,3,5.2,'x',1)
    for x in(-12,-4,4,12): window(W,TRM,GL if x!=4 else LT,x,hy,5.2,3.2,5.6,'y',1);window(W,TRM,GL,x,hy,16,3,5.2,'y',1)
    TRM.box(-2.2,2.2,-hy-.35,-hy,z0,z0+8.6);DK.box(-1.7,1.7,-hy-.5,-hy-.3,z0,z0+8)
    ST.box(9,12.4,1.5,4.6,20,39.5);ST.box(8.7,12.7,1.2,4.9,38.6,39.3)
    return dict(Farm_Paint_Walls=W,Farm_Paint_Trim=TRM,Farm_Wood_Roof=RF,Farm_Wood_Deck=DK,Stone=ST,Glass=GL,Glow=LT)
def barn(): # open at both ends: cars drive through. 46 wide, 66 long, opening 20 wide and 16 high
    W,TRM,RF,IN,ST=[P() for _ in range(5)];hx,hy=23,33;zs=17;kx,kz=14.5,31;rz=39;ow,oh=10,16.5;r=np.random.default_rng(4)
    for s in(-1,1): 
        a,b=((s*hx,-hy,0),(s*hx,hy,0)) if s>0 else ((s*hx,hy,0),(s*hx,-hy,0));up=lambda p,z:(p[0],p[1],z);W.quad(a,b,up(b,zs),up(a,zs),rot=True);e=s*(hx-.4);a,b=((e,hy,0),(e,-hy,0)) if s>0 else ((e,-hy,0),(e,hy,0));IN.quad(a,b,up(b,zs),up(a,zs),rot=True)
        for d,M_ in((0,W),(-.4,IN)):
            y=s*(hy+d);f=(lambda *q:M_.quad(*[(x,y,z) for x,z in(q if (s<0)==(d==0) else q[::-1])],rot=(s<0)==(d==0)))
            f((-hx,0),(-ow,0),(-ow,zs),(-hx,zs));f((ow,0),(hx,0),(hx,zs),(ow,zs));f((-ow,oh),(ow,oh),(ow,zs),(-ow,zs));f((-hx,zs),(hx,zs),(kx,kz),(-kx,kz))
            t=[(-kx,y,kz),(kx,y,kz),(0,y,rz)];M_.tri(*(t if (s<0)==(d==0) else t[::-1]))
        y=s*hy
        for x in(-ow,ow): TRM.box(x-.45,x+.45,y-.4,y+.4,0,oh)
        TRM.box(-ow-.5,ow+.5,y-.45,y+.45,oh,oh+.9)
        for x in(-1,1): # the doors stand open against the wall, sagging a little
            X=sorted((x*(ow+.6),x*(ow+10.2)));yy=sorted((y+s*.45,y+s*.85));W.box(X[0],X[1],yy[0],yy[1],.5,oh-.2,rot=True);d=y+s*1.0
            for z in(1.4,oh/2,oh-1.2): TRM.beam((X[0]+.2,d,z),(X[1]-.2,d,z),.9,.3)
            TRM.beam((X[0]+.5,d,1.6),(X[1]-.5,d,oh/2),.7,.25);TRM.beam((X[0]+.5,d,oh-1.4),(X[1]-.5,d,oh/2),.7,.25)
        yy=sorted((y+s*.05,y+s*.35));IN.box(-3.6,3.6,yy[0],yy[1],22,28.6,rot=True);TRM.box(-4,4,y-.4,y+.4,28.6,29.3);TRM.box(-4,4,y-.4,y+.4,21.4,22)
    o=2.4
    for s in(-1,1):
        q=[(s*(hx+1.5),zs-2.4),(s*kx,kz),(0,rz)]
        for (xa,za),(xb,zb) in zip(q,q[1:]):
            n=6
            for i in range(n): # old tin sheets, some slipped
                y0=-hy-o+(2*hy+2*o)*i/n;y1=-hy-o+(2*hy+2*o)*(i+1)/n;j=r.uniform(0,.22);c=[(xa,y0,za+j),(xa,y1,za+j),(xb,y1,zb+j),(xb,y0,zb+j)];RF.slab(*(c if s>0 else [c[1],c[0],c[3],c[2]]),.28)
    for y in(-22,-11,0,11,22): # frame
        for x in(-15,15): TRM.box(x-.6,x+.6,y-.6,y+.6,0,kz-2);TRM.beam((x,y,zs-5),(x*.45,y,zs+1.5),.7)
        TRM.box(-22.4,22.4,y-.5,y+.5,zs+.8,zs+2)
        for s in(-1,1): TRM.beam((s*22.3,y,zs-.3),(s*kx,y,kz-.7),.8);TRM.beam((s*kx,y,kz-.7),(0,y,rz-.8),.8)
    for x in(-1,1): ST.box(x*hx-.9,x*hx+.9,-hy-.6,hy+.6,-3,1)
    for x in(-23.1,23.1):
        for y in(-26,-9,9,26): TRM.box(x-.2,x+.2,y-1.8,y+1.8,7,10.6);
    return dict(Farm_Red_Walls=W,Farm_Wood_Inside=IN,Farm_Wood_Frame=TRM,Farm_Tin_Roof=RF,Stone=ST)
def silo():
    B,S,L=P(),P(),P();R,h=11,30;n=24;r=np.random.default_rng(2)
    a=[(R*math.cos(i*2*math.pi/n),R*math.sin(i*2*math.pi/n)) for i in range(n+1)]
    for i in range(n):
        k=len(B.v);(x0,y0),(x1,y1)=a[i],a[i+1]
        for x,y,z in((x0,y0,0),(x1,y1,0),(x1,y1,h),(x0,y0,h)): B.v.append(np.array((x,y,z),float));B.n.append(np.array((x/R,y/R,0)));B.t.append((z/T8,(math.atan2(y0,x0)*R+(0 if (x,y)==(x0,y0) else 2*math.pi*R/n))/T8))
        B.f+=[(k,k+1,k+2),(k,k+2,k+3)];B.tri((x0*1.05,y0*1.05,h-.3),(x1*1.05,y1*1.05,h-.3),(0,0,h+7),rot=True);S.quad((x0*1.06,y0*1.06,-2),(x1*1.06,y1*1.06,-2),(x1*1.06,y1*1.06,1),(x0*1.06,y0*1.06,1));S.tri((0,0,1),(x0*1.06,y0*1.06,1),(x1*1.06,y1*1.06,1))
    B.box(-1.4,1.4,-1.4,1.4,h+6,h+8.2)
    for x in(-.9,.9): L.beam((x,-R-.7,1),(x,-R-.7,h+.5),.22)
    for z in np.arange(2,h,1.4): L.beam((-.9,-R-.7,z),(.9,-R-.7,z),.16)
    L.box(-1.8,1.8,-R-.35,-R+.3,1,7)
    return dict(Farm_Tin_Bin=B,Farm_Wood_Ladder=L,Stone=S)
def pump():
    F,RT,V=P(),P(),P();h=46;b,t=5.2,1.0;c=lambda z,i:np.array(((-1,1,1,-1)[i]*(b+(t-b)*z/h),(-1,-1,1,1)[i]*(b+(t-b)*z/h),z))
    for i in range(4): F.beam(c(-1.5,i),c(h,i),.42)
    zs=[0,9,17.5,25.5,33,40,h]
    for a_,b_ in zip(zs,zs[1:]):
        for i in range(4): j=(i+1)%4;F.beam(c(b_,i),c(b_,j),.24);F.beam(c(a_,i),c(b_,j),.16);F.beam(c(a_,j),c(b_,i),.16)
    F.box(-2.3,2.3,-2.3,2.3,h-3.4,h-3);V.beam((0,-1.5,h+1),(0,9,h+1),.35);V.quad((0,7,h-1.2),(0,12.5,h-2.2),(0,12.5,h+4.2),(0,7,h+3.2));V.quad((0,7,h+3.2),(0,12.5,h+4.2),(0,12.5,h-2.2),(0,7,h-1.2))
    o=np.array((0,-2.,h+1));n=16                                       # rotor turns round its own middle
    for i in range(n):
        a=i*2*math.pi/n;d=np.array((math.cos(a),0,math.sin(a)));s=np.array((-math.sin(a),0,math.cos(a)));k=np.array((0,.55,0))
        q=[o+d*2.2-s*.35-k*.4,o+d*7-s*1.0-k,o+d*7+s*1.0+k,o+d*2.2+s*.35+k*.4];RT.quad(*q);RT.quad(*q[::-1])
    for R_ in(3.4,6.4):
        for i in range(n): a,b2=i*2*math.pi/n,(i+1)*2*math.pi/n;RT.beam(o+R_*np.array((math.cos(a),0,math.sin(a))),o+R_*np.array((math.cos(b2),0,math.sin(b2))),.14)
    RT.box(-.6,.6,-2.7,-1.3,h+.4,h+1.6)
    return dict(Farm_Wood_Tower=F,Farm_Tin_Vane=V,Farm_Tin_Rotor=RT)
def bale():
    B=P();R,w,n=2.9,2.7,16
    for i in range(n):
        a,b=i*2*math.pi/n,(i+1)*2*math.pi/n;p=lambda t,x,r=R:np.array((x,r*math.cos(t),R*.97+r*math.sin(t)));k=len(B.v)
        for t,x in((a,-w),(a,w),(b,w),(b,-w)): B.v.append(p(t,x));B.n.append(np.array((0,math.cos(t),math.sin(t))));B.t.append((t*R/T8,x/T8))
        B.f+=[(k,k+2,k+1),(k,k+3,k+2)];B.tri(p(a,w),p(b,w),(w+.15,0,R*.97));B.tri(p(b,-w),p(a,-w),(-w-.15,0,R*.97))
    return dict(Farm_Straw_Bale=B)
def shed(): # half fallen in
    W,F,RF=P(),P(),P();hx,hy=9,7;r=np.random.default_rng(3)
    for s in(-1,1):
        x=-hx
        while x<hx-.1:
            w=r.uniform(.8,1.3);h=(11+.28*x+r.normal(0,.35))*(1 if s<0 or x<2 else r.uniform(.25,.8))
            if r.random()>.13: W.box(x,min(x+w-.08,hx),s*hy-.14,s*hy+.14,-1,max(h,1.5),rot=True)
            x+=w
        y=-hy
        while y<hy:
            w=r.uniform(.8,1.3);h=(8.4 if s<0 else 13.4)*(1 if s>0 else r.uniform(.6,1))
            if r.random()>.16: W.box(s*hx-.14,s*hx+.14,y,min(y+w-.08,hy),-1,h,rot=True)
            y+=w
    for x,y,h in((-hx,-hy,8.6),(-hx,hy,7.2),(hx,-hy,13.8),(hx,hy,13.6),(0,-hy,11),(0,hy,10.4)): F.box(x-.4,x+.4,y-.4,y+.4,-1,h)
    F.beam((-hx,-hy,8.6),(hx,-hy,13.8),.6);F.beam((-hx,hy,7.2),(hx,hy,13.6),.6)
    for i in range(7):
        y0=-hy-1.2+i*2.35;q=r.uniform(-.3,.3)
        if i==4: continue
        RF.slab((-hx-1.3,y0+2.25,8.1-.13*i+q),(-hx-1.3,y0,8.3-.13*i+q),(hx+1.3,y0,14.3+q*.5),(hx+1.3,y0+2.25,14.2+q*.5),.14)
    F.beam((-3,hy+2,.3),(6,hy+4.5,.5),.6);RF.slab((1,hy+1.4,.2),(5.4,hy+1.9,.2),(5,hy+9,1.3),(.6,hy+8.6,1.0),.14)
    return dict(Farm_Wood_Walls=W,Farm_Wood_Frame=F,Farm_Tin_Roof=RF)
ALL=dict(Farm_House=house,Farm_Barn=barn,Farm_Silo=silo,Farm_WindPump=pump,Farm_Bale=bale,Farm_Shed=shed)
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True);MT={k:(lambda m:m)(None) for k in()}
    def tex(n):
        m=bpy.data.materials.new(n);m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF'];i=nt.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(OUT2+n+'.png');nt.links.new(i.outputs[0],b.inputs[0]);b.inputs['Roughness'].default_value=.85;return m
    def plain(n,c,e=0):
        m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs[0].default_value=(*c,1);b.inputs['Roughness'].default_value=.3 if n=='Glass' else .9
        if e: b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=e
        return m
    MT={n:tex(n) for n in('Farm_Wood','Farm_Paint','Farm_Red','Farm_Tin','Farm_Straw')};MT.update(Stone=plain('Stone',(.28,.25,.22)),Glass=plain('Glass',(.05,.06,.07)),Glow=plain('Glow',(1,.55,.2),2.2))
    keep={}
    for name,fn in ALL.items():
        clear();ps=fn();os_=[]
        for pn,m in ps.items(): o=obj(m,pn,MT['_'.join(pn.split('_')[:2])]);[setattr(q,'use_smooth',q.use_smooth) for q in o.data.polygons];os_.append(o);o.select_set(True)
        v=np.array([p for m in ps.values() for p in m.v]);print(name,{k:len(m.f) for k,m in ps.items()},sum(len(m.f) for m in ps.values()),'tris',(v.max(0)-v.min(0)).round(1),'low',v[:,2].min().round(1))
        bpy.ops.export_scene.fbx(filepath=OUT2+name+'.fbx',use_selection=True,apply_scale_options='FBX_SCALE_ALL',mesh_smooth_type='OFF',path_mode='STRIP',add_leaf_bones=False,bake_anim=False)
        keep[name]=[o.data for o in os_]
    clear();S=1/.28
    from mathutils import Matrix
    for name,x,y,a in(('Farm_House',-42,0,18),('Farm_Barn',34,26,-24),('Farm_Silo',82,46,0),('Farm_Silo',106,58,40),('Farm_WindPump',-4,40,25),('Farm_Shed',-88,26,20),('Farm_Bale',14,-26,30),('Farm_Bale',22,-30,70)):
        for d in keep[name]: o=bpy.data.objects.new('i',d);bpy.context.scene.collection.objects.link(o);o.matrix_world=Matrix.Translation((x,y,0))@Matrix.Rotation(math.radians(a),4,'Z')@Matrix.Scale(S,4)
    g=plain('g',(.20,.145,.085));bpy.ops.mesh.primitive_plane_add(size=4000);bpy.context.object.data.materials.append(g);world((.75,.66,.56),.75);sun(24,-38,4.,(1,.78,.52),.01)
    render('/tmp/farm_view.png',(-10,-118,20),(2,10,13),1500,760,None,26,False,40,0)

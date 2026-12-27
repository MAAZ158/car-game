import sys,pickle,subprocess
from lanes import *
H=kbase.H;DD=pickle.load(open('plan.pkl','rb'));random.seed(5)
cam,tgt=[np.array(eval('('+a+')'),float) for a in sys.argv[1:3]];fov=float(sys.argv[3]);out=sys.argv[4]
W,Hh=2400,1350;f=tgt-cam;f/=np.linalg.norm(f);r=np.cross(f,[0,1,0]);r/=np.linalg.norm(r);u=np.cross(r,f);k=W/2/math.tan(math.radians(fov/2))
Pn=[[],[],[]];Cn=[];En=[];sun=np.array([-.6,.35,.45]);sun/=np.linalg.norm(sun)
LG=[] # warm lights for the ground
for n,w,p,kd in L:
    l=LineString(p)
    for t in np.arange(8,l.length,13 if kd!='car' else 44): q=l.interpolate(t);LG.append((q.x,q.y,1.0 if kd!='car' else .8))
LG+= [(x,z,.9) for x,z in((-1396,-216),(-1396,-460),(-1290,-300),(-1250,-330),(-1600,-540),(-1428,-900),(-1158,-880),(-1800,-905))]
for i in('kita_1','kita_2','kita_3','kita_r1','drift_loop','market_st'):
    for t in np.arange(20,line[i].length,60): q=line[i].interpolate(t);LG.append((q.x,q.y,.7))
LG=np.array(LG)
def glow(x,z): d=(LG[:,0]-x)**2+(LG[:,1]-z)**2;return min(1.5,float((LG[:,2]*np.exp(-d/520)).sum()))
def tri(a,b,c_,col,e=0,lit=None):
    if e: v=np.array(col,float)
    else:
        n=np.cross(b-a,c_-a);n=n/(np.linalg.norm(n)+1e-9);s=.40+.34*max(0,abs(n@sun));m=(a+b+c_)/3;g=glow(m[0],m[2]) if lit is None else lit;v=np.array(col,float)*(np.array([.86,.86,1.16])*s+np.array([1.,.62,.27])*.62*g)
    Pn[0].append(a);Pn[1].append(b);Pn[2].append(c_);Cn.append(v[::-1]);En.append(e)
V=lambda x,y,z:np.array([x,y,z],float)
def quad(a,b,c_,d,col,e=0,lit=None): tri(a,b,c_,col,e,lit);tri(a,c_,d,col,e,lit)
exn=EX.buffer(13);S_=prep(EX);W_=prep(exn);Cq=prep(CAR);wat=prep(unary_union(DD['pond']));
stp=7
for x in range(-2140,-1010,stp):
    for z in range(-1050,10,stp):
        p=Point(x+stp/2,z+stp/2);col=(58,60,68) if S_.contains(p) else (112,106,102) if Cq.contains(p) else (150,146,140) if W_.contains(p) else (60,110,124) if wat.contains(p) else (92,122,70) if (x//21+z//21)%2 else (97,128,74)
        q=[V(a,H(a,b),b) for a,b in((x,z),(x+stp,z),(x+stp,z+stp),(x,z+stp))];quad(*q,col)
def strip(P,w,col,off,lift):
    s=LineString(P);n=max(2,int(s.length/6));pts=[s.interpolate(i/n,normalized=True) for i in range(n+1)]
    prev=None
    for i,p in enumerate(pts):
        a,b=pts[max(i-1,0)],pts[min(i+1,n)];d=math.hypot(b.x-a.x,b.y-a.y);nx,nz=-(b.y-a.y)/d,(b.x-a.x)/d;y=H(p.x,p.y)+lift;cur=(V(p.x+nx*(off-w/2),y,p.y+nz*(off-w/2)),V(p.x+nx*(off+w/2),y,p.y+nz*(off+w/2)))
        if prev: quad(prev[0],prev[1],cur[1],cur[0],col if i%2 or off==0 and lift<.5 else tuple(int(v*.8) for v in col))
        prev=cur
def bx(c_,X,Z,w,h,d,col,e=0,lit=None):
    b=[c_+X*w/2*i+Z*d/2*j for i,j in((-1,-1),(1,-1),(1,1),(-1,1))];up=V(0,h,0);t=[p+up for p in b]
    for i in range(4): quad(b[i],b[(i+1)%4],t[(i+1)%4],t[i],col,e,lit)
    quad(*t,col,e,lit)
I3,K3=V(1,0,0),V(0,0,1)
def lantern(x,y,z,s=1.6,col=(255,176,84)): bx(V(x,y,z),I3,K3,s,s*1.3,s,col,1)
for n,w,p,kd in L:
    if kd=='car': continue
    strip(p,w,(186,174,152) if kd=='stairs' else (140,112,90),0,.9);l=LineString(p)
    for t in np.arange(6,l.length,15):
        a,b=l.interpolate(t),l.interpolate(t+.5);d=math.hypot(b.x-a.x,b.y-a.y) or 1
        for s in(-1,1):
            x,z=a.x-(b.y-a.y)/d*s*(w/2+1),a.y+(b.x-a.x)/d*s*(w/2+1);y=H(x,z);bx(V(x,y,z),I3,K3,.7,8.5,.7,(90,50,40));lantern(x,y+8.2,z,2.3 if w>12 else 1.8,(255,150,70) if kd=='stairs' else (255,120,60))
for x,z,_ in LG[-60:]: pass
for n,w,p,kd in L:
    if kd!='car': continue
    l=LineString(p)
    for t in np.arange(8,l.length,44): q=l.interpolate(t);q2=l.interpolate(t+.5);d=math.hypot(q2.x-q.x,q2.y-q.y) or 1;x,z=q.x-(q2.y-q.y)/d*(w/2+2),q.y+(q2.x-q.x)/d*(w/2+2);bx(V(x,H(x,z),z),I3,K3,.7,15,.7,(60,60,66));lantern(x,H(x,z)+15,z,2.2,(255,206,130))
WC={'wood':(104,76,58),'white':(196,188,172),'flat':(150,140,128),'shop':(136,98,72),'bar':(110,60,46),'inn':(120,58,40),'salon':(214,168,160),'arcade':(70,62,74),'temple':(118,70,52),'bath':(176,164,146),'music':(74,66,88),'tea':(110,84,56),'tower':(170,52,40),'dealer':(206,196,178)}
RF=(66,74,86)
def house(q,kd,h):
    c_=np.array(q.minimum_rotated_rectangle.exterior.coords)[:4];o=c_.mean(0);e1,e2=c_[1]-c_[0],c_[2]-c_[1];w,d=np.hypot(*e1),np.hypot(*e2)
    if d>w: e1,e2,w,d=e2,-e1,d,w
    X=V(e1[0]/w,0,e1[1]/w);Z=V(e2[0]/d,0,e2[1]/d);ys=[H(*p) for p in c_];y0=min(ys)-1;y=(max(ys)+min(ys))/2 if kd not in('inn',) else H(o[0]+20,o[1])
    base=V(o[0],y0,o[1]);col=WC[kd]
    if kd=='tower':
        for i in(-1,1):
            for j in(-1,1): bx(base+X*8*i+Z*8*j,X,Z,2,h,2,col)
        for l_ in range(1,5): bx(base+V(0,l_*h/5,0),X,Z,18-l_,1.2,18-l_,(110,40,34));lantern(o[0]+8,y0+l_*h/5+2,o[1]+8,2.4);lantern(o[0]-8,y0+l_*h/5+2,o[1]+8,2.4)
        bx(base+V(0,h,0),X,Z,20,9,20,(255,190,110),1);roof(base+V(0,h+9,0),X,Z,26,26,10,RF);return
    fl=1
    if kd=='inn':
        for f_ in range(5):
            ww,dd=w-f_*6,d-f_*5;yy=y0+f_*14 if f_ else y0;b=V(o[0],y-16+f_*14,o[1]);bx(b if f_ else V(o[0],y0-4,o[1]),X,Z,ww,14 if f_ else y-2-y0+4,dd,col)
            win(b,X,Z,ww,dd,3.5,7,.96,(255,190,96));bx(b+V(0,13,0),X,Z,ww+7,1.4,dd+7,(58,62,74))
            for i in range(-3,4): p=b+X*i*ww/7+Z*(dd/2+3);lantern(p[0],p[1]+10,p[2],2,(255,96,56));p=b-X*(ww/2+3)+Z*i*dd/7;lantern(p[0],p[1]+10,p[2],2,(255,96,56));p=b+X*(ww/2+3)+Z*i*dd/7;lantern(p[0],p[1]+10,p[2],2,(255,96,56))
        roof(V(o[0],y-16+70,o[1]),X,Z,w-18,d-14,13,RF);return
    bx(base,X,Z,w,y+h*.74-y0,d,col)
    fr={'bar':(255,150,70),'salon':(255,206,170),'arcade':(255,70,170),'music':(190,110,255),'shop':(255,200,120)}.get(kd,(255,198,116))
    nf=max(1,int(h*.74/10))
    for f_ in range(nf): win(V(o[0],y+f_*10,o[1]),X,Z,w,d,2.6,5.2,.62 if kd in('wood','white','flat') else .9,fr)
    if kd in('flat','music','dealer'): bx(V(o[0],y+h*.74,o[1]),X,Z,w+1.5,1.5,d+1.5,(120,116,112))
    else: roof(V(o[0],y+h*.74,o[1]),X,Z,w+4,d+4,h*.3,RF if kd!='bath' else (70,96,112))
    if kd=='arcade':
        for s in(-1,1): bx(V(o[0],y+13,o[1])+Z*s*(d/2+.6),X,Z,18,3,1,(80,230,255),1);bx(V(o[0],y+2,o[1])+X*s*(w/2+.6),X,Z,1,9,5,(255,70,190),1)
    if kd=='bath': bx(V(o[0]+16,y,o[1]-14),X,Z,6,74,6,(170,160,150));lantern(o[0]+16,y+75,o[1]-14,3,(255,90,60))
def roof(b,X,Z,w,d,h,col):
    a=[b+X*w/2*i+Z*d/2*j for i,j in((-1,-1),(1,-1),(1,1),(-1,1))];m1,m2=b-X*w*.32+V(0,h,0),b+X*w*.32+V(0,h,0);quad(a[0],a[1],m2,m1,col);quad(a[3],a[2],m2,m1,col);tri(a[0],a[3],m1,col);tri(a[1],a[2],m2,col)
def win(b,X,Z,w,d,ww,wh,pr_,col):
    for A_,B_,a_,b_ in((X,Z,w,d),(Z,X,d,w)):
        n=max(1,int(a_/7.5))
        for i in range(n):
            for s in(-1,1):
                if random.random()>pr_: continue
                t=(i+.5)/n-.5;p=b+A_*t*a_+B_*s*(b_/2+.15)+V(0,3,0);fz=random.uniform(.72,1.05);q=[p-A_*ww/2,p+A_*ww/2,p+A_*ww/2+V(0,wh,0),p-A_*ww/2+V(0,wh,0)];quad(*q,tuple(min(255,v*fz) for v in col),1)
for q,kd,h in DD['HO']: house(q,kd,h)
TC={1:(72,112,56),2:(186,78,48),3:(104,140,64),4:(48,84,56),5:(222,140,170)}
for x,z,kd,s in DD['trees']:
    y=H(x,z);g=glow(x,z);R=11*s;ring=[(math.cos(a),math.sin(a)) for a in np.linspace(0,6.283,8)]
    for h0,h1,q in((0,12,1),(9,16,R*.75),(14,24,R),(22,31,R*.62)):
        for a,b in zip(ring,ring[1:]):
            A=V(x+a[0]*q,y+h0*s,z+a[1]*q);B=V(x+b[0]*q,y+h0*s,z+b[1]*q);U=V(0,(h1-h0)*s,0);cc=(86,66,52) if q==1 else tuple(v*(.8+.06*(h0>12)+.12*(h0>20)) for v in TC[kd]);quad(A,B,B+U,A+U,cc,0,g*.8);tri(A+U,B+U,V(x,y+(h1+2)*s,z),cc,0,g*.8)
# tunnel mouths and gates
for x,dx in((-1424,1),(-1108,-1)):
    z=-438 if dx>0 else -446;y=H(-1480 if dx>0 else -1062,z)
    bx(V(x,y-2,z),I3,K3,6,30,44,(128,78,58));bx(V(x-dx*3.4,y,z),I3,K3,1,18,27,(255,176,84),1)
def gate(x,z,ax,s=1):
    y=H(x,z);X_,Z_=(I3,K3) if ax else (K3,I3)
    for i in(-1,1): bx(V(x,y,z)+X_*10*s*i,X_,Z_,1.8,18*s,1.8,(196,54,40))
    bx(V(x,y+13*s,z),X_,Z_,22*s,1.6,1.4,(196,54,40));bx(V(x,y+18*s,z),X_,Z_,29*s,2.2,2.4,(196,54,40));bx(V(x,y+20.2*s,z),X_,Z_,31*s,1,3,(50,44,46))
gate(-1462,-300,False);gate(-1346,-306,False,.9);gate(-1562,-552,False,.8)
P=[np.array(p)-cam for p in Pn];C_=np.array(Cn);E=np.array(En,float)
o=[]
for p in P: zc=p@f;zz=np.maximum(zc,1);o.append(np.stack([W/2+k*(p@r)/zz,Hh/2-k*(p@u)/zz,zc],1))
a=np.concatenate(o+[C_,E[:,None]],1).astype(np.float32);print(len(a),'triangles')
im=np.frombuffer(subprocess.run(['./zn',str(W),str(Hh)],input=a.tobytes(),stdout=subprocess.PIPE).stdout,np.float32).reshape(Hh,W,3).copy()
em=im[...,0]>600;im[...,0][em]-=1000
gl_=np.where(em[...,None],im,0).astype(np.float32);b=sum(cv2.GaussianBlur(cv2.resize(gl_,(W//4,Hh//4),interpolation=cv2.INTER_AREA),(0,0),s)*w for s,w in((2.2,.75),(7,.65),(22,.55)))
im=im+cv2.resize(b,(W,Hh));im=255*(1-np.exp(-np.clip(im,0,None)/165));im=cv2.resize(np.clip(im*1.12,0,255).astype(np.uint8),(1600,900),interpolation=cv2.INTER_AREA);cv2.imwrite(out,im,[1,90])

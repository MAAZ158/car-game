import sys,math,numpy as np
src=open('/home/claude/rb/t/rm.py').read().replace("t/mo.txt","t/base.txt")
a=src.index("SS=2;NW");pre,post=src[:a],src[a:]
pre=pre.split("for i in range(72):")[0] if "for i in range(72):" in pre else pre
exec(pre)
PY=18.51
from scipy.interpolate import CubicSpline,PchipInterpolator
X0,X1=-262,-36;NJ=12;Zs=[1330+j*14.2 for j in range(NJ)]
def prof(j):
    s=j/(NJ-1);sd=.56-.14*math.sin(math.pi*s*1.0)+.10*s
    c=CubicSpline([0,.24+.04*s,sd,1.0],[0,38+10*math.sin(math.pi*s),21+3*s,46+20*(1-s)],bc_type=((1,150),(1,70)))
    return c
def box3(p,q,w,t,col,al=1,zoff=0):
    p,q=np.array(p,float),np.array(q,float);d=q-p;L=np.linalg.norm(d);d/=L;z=np.array([0,0,1.]);n=np.cross(z,d);n/=np.linalg.norm(n)
    if n[1]<0:n=-n
    boxf((p+q)/2,d,n,z,(L+.25,t,w),col,al)
N=40;W2=8
for j in range(NJ):
    c=prof(j);P_=[(X0+(X1-X0)*i/N,PY+float(c(i/N)),Zs[j]) for i in range(N+1)]
    for i in range(N):
        p,q=P_[i],P_[i+1]
        box3(p,q,W2,1.1,(226,224,218))
        for sg in(-1,1): box3((p[0],p[1]-.75,p[2]+sg*3.6),(q[0],q[1]-.75,q[2]+sg*3.6),.5,.3,(150,205,255))
    if j<NJ-1:
        c2=prof(j+1)
        for i in range(2,N):
            u0,u1=i/N,(i+1)/N;f0=lambda u:PY+(float(c(u))+float(c2(u)))/2
            box3((X0+(X1-X0)*u0,f0(u0)-.2,Zs[j]+7.1),(X0+(X1-X0)*u1,f0(u1)-.2,Zs[j]+7.1),6.6,.25,(150,185,215),.42)
# slim V columns under the valley and the tall end
def rod(p,q,w):
    p,q=np.array(p,float),np.array(q,float);d=q-p;L=np.linalg.norm(d);d/=L;a_=np.cross(d,[0,0,1.]);a_/=np.linalg.norm(a_);b_=np.cross(d,a_);boxf((p+q)/2,a_,d,b_,(w,L,w),(232,230,225))
for j in(1,4,7,10):
    c=prof(j)
    for ub,ue in((.52,.46),(.52,.62),(.84,.78),(.84,.93)):
        rod((X0+(X1-X0)*ub,PY,Zs[j]),(X0+(X1-X0)*ue,PY+float(c(ue))-.6,Zs[j]),2.2)
# turntables with cars
def car(x,z,ang,col):
    ca,sa=math.cos(ang),math.sin(ang);ax=(ca,0,sa);az=(-sa,0,ca)
    boxf((x,PY+2.9,z),ax,(0,1,0),az,(16,2.2,7.4),col);boxf((x-.8*ca,PY+4.7,z-.8*sa),ax,(0,1,0),az,(7.5,1.7,6),(28,32,42))
    for a_ in(-5,5):
        for b_ in(-3.5,3.5): boxf((x+a_*ca-b_*sa,PY+2,z+a_*sa+b_*ca),ax,(0,1,0),az,(3,3,.8),(20,20,22))
    boxf((x+8*ca,PY+3.1,z+8*sa),ax,(0,1,0),az,(.4,.6,6.4),(150,205,255))
for (x,z),an,co in zip(((-196,1452),(-140,1395),(-82,1446)),(-.6,.5,-2.4),((200,40,40),(235,175,40),(60,130,220))):
    poly(Point(x,z).buffer(14,10),PY,PY+.35,(150,205,255));poly(Point(x,z).buffer(13,10),PY+.3,PY+1.,(214,212,206));PY+=1;car(x,z,an,co);PY-=1
car(-120,1492,3.0,(230,230,232))
pool=Point(0,0).buffer(1,24)
from shapely import affinity
pool=affinity.translate(affinity.scale(pool,96,62),-140,1424);pool=Polygon(list(pool.exterior.coords))
poly(pool.buffer(1.4),PY,PY+.05,(150,205,255));poly(pool,PY,PY+.1,(255,0,255))
F0=list(F);real=out
def ren(L,name):
    global F,out
    F=L;out=name;exec(post,globals());return cv2.imread(name).astype(np.float32)
WAT=(255,0,255)
main=ren([(p,n,(40,62,92) if c==WAT else c,a) for p,n,c,a in F0],'/tmp/x1.png')
mask=ren([(p,n,(255,255,255) if c==WAT else (0,0,0),a) for p,n,c,a in F0],'/tmp/x2.png')[...,1:2]/255
mask=np.where(mask>.5,1,np.where(mask<.36,0,mask))*1.0
hzn=main.shape[0]
full=post;i0=post.index('from ramp0 import rd');i1=post.index('for pts,n,col,al in F:');post=post[:i0]+post[i1:]
ref=ren([([np.array([p[0],2*PY-p[1],p[2]]) for p in ps],np.array([n[0],-n[1],n[2]]),c,a) for ps,n,c,a in F0 if c!=WAT and max(p[1] for p in ps)>PY+.4 and min(p[1] for p in ps)>PY-1],'/tmp/x3.png')
yy=np.arange(ref.shape[0])[:,None,None]/ref.shape[0]
mask[:int(.3*len(mask))]=0
cv2.imwrite(real,np.clip(main*(1-mask)+(np.array([52,36,22])+ref*.62)*mask,0,255).astype(np.uint8))

import sys;sys.path.insert(0,'/home/claude/kita')
from kbase import *
import pickle,subprocess
from shapely.prepared import prep
F=pickle.load(open('forest.pkl','rb'));rs=np.random.RandomState(3);W,Hh=2400,1350
L_=np.array([.45,.8,-.35]);L_/=np.linalg.norm(L_)
def ico():
    t=(1+5**.5)/2;v=np.array([(-1,t,0),(1,t,0),(-1,-t,0),(1,-t,0),(0,-1,t),(0,1,t),(0,-1,-t),(0,1,-t),(t,0,-1),(t,0,1),(-t,0,-1),(-t,0,1)],float);v/=np.linalg.norm(v[0]);f=np.array([(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)])
    T=v[f];o=[]
    for a,b,c in T:
        d,e,g=(a+b)/2,(b+c)/2,(c+a)/2;o+=[(a,d,g),(d,b,e),(g,e,c),(d,e,g)]
    o=np.array(o);return o/np.linalg.norm(o,axis=2,keepdims=True)
I=ico()
def tube(a,b,r0,r1,n=6):
    a,b=np.array(a,float),np.array(b,float);d=b-a;d/=np.linalg.norm(d);u=np.cross(d,[.3,.1,.9]);u/=np.linalg.norm(u);w=np.cross(d,u);o=[]
    for i in range(n):
        t0,t1=i*2*math.pi/n,(i+1)*2*math.pi/n;p=[a+r0*(u*math.cos(t)+w*math.sin(t)) for t in(t0,t1)];q=[b+r1*(u*math.cos(t)+w*math.sin(t)) for t in(t0,t1)];o+=[(p[0],p[1],q[1]),(p[0],q[1],q[0])]
    return np.array(o)
def tree(R,H,kind,seed): # many small irregular puffs on limbs, open underneath
    r=np.random.RandomState(seed);tr=[tube((0,-1.5,0),(r.randn()*.5,H*.24,r.randn()*.5),1.45,1.05,8)];lv=[]
    top=np.array([0,H*.24,0])
    if kind=='cedar':
        tr=[tube((0,-1,0),(0,H*.9,0),1.3,.3)]
        for k in range(26): y=H*(.16+.82*k/26);q=R*(1-k/27)*.62;a=r.rand()*6.28;lv.append(I*np.array([R*(1-k/28)*.6+1,2.6,R*(1-k/28)*.6+1])*(1+.25*r.rand(*I.shape[:2])[...,None])+np.array([q*math.cos(a)*.5,y,q*math.sin(a)*.5]))
        return tr,lv
    m=r.randint(5,8)
    for i in range(m):
        a=i*6.28/m+r.randn()*.35;l=R*r.uniform(.45,.8);e=np.array([l*math.cos(a),H*r.uniform(.5,.75),l*math.sin(a)]);tr.append(tube(top,e,.62,.16,5))
        for k in range(r.randint(4,7)): c=e*r.uniform(.72,1.18)+r.randn(3)*np.array([R*.2,H*.07,R*.2]);c[1]=max(c[1],H*.45);q=R*r.uniform(.17,.32);lv.append((I*np.array([q,q*.62,q]))*(1+.38*(r.rand(*I.shape[:2])[...,None]-.4))+c)
    for k in range(9): a,l=r.rand()*6.28,R*.5*r.rand()**.5;q=R*r.uniform(.2,.34);lv.append(I*np.array([q,q*.6,q])*(1+.38*(r.rand(*I.shape[:2])[...,None]-.4))+np.array([l*math.cos(a),H*r.uniform(.74,.94),l*math.sin(a)]))
    return tr,lv
SP={1:[(15,28.6,'s')]*1,2:[(14.3,32.9,'s')],3:[(17.5,26.4,'s')],4:[(13,58,'cedar')],5:[(14,40,'s')],6:[(13,30,'s')]}
TM={}
for k,l in SP.items():
    for v in range(4):
        tr,lv=tree(*l[0],k*10+v);t=np.concatenate(tr);g=np.concatenate(lv);TM[k,v]=(t,g,np.concatenate([np.full(len(q),rs.uniform(.86,1.08)) for q in lv]))
COL={(1,1):(250,226,230),(1,2):(246,204,214),(1,3):(236,172,190)};BA=(84,66,60)
def draw(cam,tgt,fov,out,road_only=False):
    cam,tgt=np.array(cam,float),np.array(tgt,float);f=tgt-cam;f/=np.linalg.norm(f);r=np.cross(f,[0,1,0]);r/=np.linalg.norm(r);u=np.cross(r,f);k=W/2/math.tan(math.radians(fov/2));buf=[]
    def push(T,C):
        p=T-cam;z=p@f;zz=np.maximum(z,.1);m=(z.min(1)>2);o=np.stack([W/2+k*(p@r)/zz,Hh/2-k*(p@u)/zz,z],2)[m];C=C[m];s=(o[:,:,0].max(1)>0)&(o[:,:,0].min(1)<W)&(o[:,:,1].max(1)>0)&(o[:,:,1].min(1)<Hh);o,C=o[s],C[s];buf.append(np.concatenate([o.reshape(-1,9),C[:,::-1],np.zeros((len(o),1))],1).astype(np.float32))
    def shade(T,c,amb=.62,d=.5): n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9;return np.clip(np.array(c,float)*(amb+d*np.clip(n@L_,-.25,1))[:,None],0,255)
    RP,TP=prep(F['road']),prep(unary_union([t.buffer(3.4) for t in F['trails']]));sh=np.zeros((720//2+20,4800//2+20),np.float32)
    for t in F['T']: cv2.circle(sh,(int((t[0]+100+6)/2),int((t[1]-4030-5)/2)),max(1,int(12*t[3]/2)),1,-1)
    sh=cv2.GaussianBlur(sh,(0,0),1.6);P=F['P'];g=[];gc=[]
    def ground(x0,x1,z0,z1,st):
        for x in np.arange(x0,x1,st):
            for z in np.arange(z0,z1,st):
                c=(x+st/2,z+st/2);d=math.hypot(c[0]-cam[0],c[1]-cam[2])
                if st<8 and d>330 or st>=8 and d<318 or d>2600: continue
                j,i=int((c[1]-4030)/8),int((c[0]+80)/8);p=Point(c);col=np.array((112,140,74),float)*rs.uniform(.93,1.06)
                if 0<=j<P.shape[0] and 0<=i<P.shape[1]:
                    q=cv2.getRectSubPix(P.astype(np.float32),(1,1),((c[0]+80)/8-.5,(c[1]-4030)/8-.5))[0,0];q=min(1,max(0,q*1.5-.3+rs.uniform(-.25,.25)));col=col*(1-q*.8)+np.array((232,190,200))*q*.8
                if TP.contains(p): col=np.array((158,136,108),float)
                lift=0
                if RP.contains(p): col=np.array((84,84,90),float);lift=.3
                a,b=int((c[1]-4030)/2),int((c[0]+100)/2)
                if 0<=a<sh.shape[0] and 0<=b<sh.shape[1]: col=col*(1-.38*min(1,sh[a,b]))
                v=[np.array([X,gy(X,Z)+lift,Z]) for X,Z in((x,z),(x+st,z),(x+st,z+st),(x,z+st))];g.append((v[0],v[1],v[2]));g.append((v[0],v[2],v[3]));gc.extend((col,col))
    lim=lambda v,a,b:max(a,min(b,v))
    ground(lim(cam[0]-340,-90,4690),lim(cam[0]+340,-90,4690),lim(cam[2]-340,3890,4730),lim(cam[2]+340,3890,4730),4);ground(lim(cam[0]-2400,-90,4690),lim(cam[0]+2400,-90,4690),3890,4730,16)
    push(np.array(g),np.array(gc)*.98)
    for n_,t in enumerate(F['T']):
        x,z,sp,s,yaw,le,ld,kind=t;o=F['out'][n_];d=math.hypot(x-cam[0],z-cam[2])
        if d>2300 or (np.array([x,cam[1],z])-cam)@f<-30: continue
        tr,lv,sc=TM[sp,n_%4];a=math.radians(yaw);c_,s_=math.cos(a),math.sin(a);R1=np.array([[c_,0,s_],[0,1,0],[-s_,0,c_]]);l=math.radians(le);ax=np.array([math.sin(ld),0,-math.cos(ld)]);K_=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]);R2=np.eye(3)+math.sin(l)*K_*-1+(1-math.cos(l))*K_@K_;M=(R2@R1).T;p0=np.array([x,gy(x,z)-.4,z])
        if d>900: lv,sc=lv[::3],sc[::3]
        c={4:(58,84,58),5:(122,152,82),6:(70,102,66)}.get(sp) or COL[1,o[7]];G_=lv@M*s+p0;c=np.array(c,float)*rs.uniform(.95,1.03);C=shade(G_,c,.74,.34)*sc[:,None];h=(G_[:,:,1].mean(1)-p0[1])/(30*s);C=C*np.clip(.78+.3*h,.72,1.05)[:,None];push(G_,np.clip(C,0,255));T_=tr@M*s+p0
        if d<700: push(T_,shade(T_,BA,.6,.4))
    a=np.concatenate(buf);im=np.frombuffer(subprocess.run(['./zd',str(W),str(Hh)],input=a.tobytes(),stdout=subprocess.PIPE).stdout,np.float32).reshape(Hh,W,3);print(out,len(a));im=np.clip(im,0,255).astype(np.uint8);im=cv2.resize(im,(1600,900),interpolation=cv2.INTER_AREA);cv2.imwrite(out,im,[1,90])
if __name__=='__main__': draw(eval('('+sys.argv[1]+')'),eval('('+sys.argv[2]+')'),float(sys.argv[3]),sys.argv[4])

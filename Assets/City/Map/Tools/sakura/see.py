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
FRD=[(LineString([(p[0],p[-1]) for p in r_0['points']]),r_0['width']) for n0 in('sf_1','sf_2','beach_rd') for r_0 in R if r_0['id']==n0]
def draw(cam,tgt,fov,out,road_only=False):
    cam,tgt=np.array(cam,float),np.array(tgt,float);f=tgt-cam;f/=np.linalg.norm(f);r=np.cross(f,[0,1,0]);r/=np.linalg.norm(r);u=np.cross(r,f);r0_,u0_,f0_=r,u,f;K0=W/2/math.tan(math.radians(fov/2));buf=[]
    def push(T,C):
        p=T-cam;z=p@f0_;zz=np.maximum(z,.1);m=(z.min(1)>2);o=np.stack([W/2+K0*(p@r0_)/zz,Hh/2-K0*(p@u0_)/zz,z],2)[m];C=C[m];s=(o[:,:,0].max(1)>0)&(o[:,:,0].min(1)<W)&(o[:,:,1].max(1)>0)&(o[:,:,1].min(1)<Hh);o,C=o[s],C[s];buf.append(np.concatenate([o.reshape(-1,9),C[:,::-1],np.zeros((len(o),1))],1).astype(np.float32))
    def shade(T,c,amb=.62,d=.5): n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9;return np.clip(np.array(c,float)*(amb+d*np.clip(n@L_,-.25,1))[:,None],0,255)
    RP,TP=prep(F['road']),prep(unary_union([t.buffer(3.4) for t in F['trails']]));sh=np.zeros((960//2+20,4900//2+20),np.float32);cx,cz,R_,r_=F['circ'];CE=Point(cx,cz)
    for t in F['T']: cv2.circle(sh,(int((t[0]+100+6)/2),int((t[1]-3830-5)/2)),max(1,int(12*t[3]/2)),1,-1)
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
                if RP.contains(p): 
                    lift=.3;hw=abs(c[1]-3998)<41 and 302<c[0]<4395;fr=not hw and c[1]>4038 and -90<c[0]<4395 and min(l.distance(p) for l,w in FRD);fr=fr if fr and fr<34 else 0;ci=CE.distance(p)<R_;col=np.array((84,84,90),float)
                    if hw or ci or fr:
                        e=(abs(c[1]-3998)-24)/16 if hw else (fr-16)/16 if fr and not ci else (CE.distance(p)-R_+16)/16;e=max(0,min(1,e))**1.4;col=np.array((166,150,142),float)*rs.uniform(.99,1.01);w=max(0,min(1,e*.75+rs.uniform(-.12,.12)*e));col=col*(1-w)+np.array((238,190,204))*w
                    if ci and CE.distance(p)<r_: col=np.array((118,146,80),float)*rs.uniform(.95,1.05);w=max(0,min(1,.55+rs.uniform(-.35,.35)));col=col*(1-w)+np.array((236,190,202))*w;lift=2
                a,b=int((c[1]-3830)/2),int((c[0]+100)/2)
                if 0<=a<sh.shape[0] and 0<=b<sh.shape[1]: col=col*(1-(.2 if lift else .34)*min(1,sh[a,b]))
                v=[np.array([X,gy(X,Z)+lift,Z]) for X,Z in((x,z),(x+st,z),(x+st,z+st),(x,z+st))];g.append((v[0],v[1],v[2]));g.append((v[0],v[2],v[3]));gc.extend((col,col))
    lim=lambda v,a,b:max(a,min(b,v))
    ground(lim(cam[0]-340,-90,4690),lim(cam[0]+340,-90,4690),lim(cam[2]-340,3840,4730),lim(cam[2]+340,3840,4730),4);ground(lim(cam[0]-2400,-90,4690),lim(cam[0]+2400,-90,4690),3840,4730,16)
    push(np.array(g),np.array(gc)*.98)
    def bx(c,sx,sy,sz,yaw,col):
        a=yaw;R0=np.array([[math.cos(a),0,math.sin(a)],[0,1,0],[-math.sin(a),0,math.cos(a)]]);q=np.array([[i,j,k] for i in(-.5,.5) for j in(-.5,.5) for k in(-.5,.5)])*[sx,sy,sz]@R0.T+c;fs=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)];T_=np.array([[q[f_[0]],q[f_[i]],q[f_[i+1]]] for f_ in fs for i in(1,2)]);push(T_,shade(T_,col,.75,.3))
    BL=(34,34,38);OTH=[(LineString([(p[0],p[-1]) for p in r_0['points']]),r_0['width']) for r_0 in R if r_0['id'] in('sf_1','sf_2','docks_rd','r6_access','hm_2','hm_3','hm_4','hm_5')]
    def chain(p,q):
        L=[np.array(p)*(1-k/6)+np.array(q)*k/6-[0,1.0*(1-(k/3-1)**2),0] for k in range(7)]
        for a,b in zip(L,L[1:]): T_=tube(a,b,.09,.09,4);push(T_,shade(T_,(120,120,126)))
    def post(x,z,y): T_=np.concatenate([tube((x,y,z),(x,y+3.3,z),.38,.38,8),tube((x,y,z),(x,y+.5,z),.55,.5,8)]);push(T_,shade(T_,BL,.9,.5));I_=I*.5+np.array([x,y+3.6,z]);push(I_,shade(I_,BL,.9,.6))
    for sg in(-1,1):
        for l,w in FRD[:2]:
            last=None
            for t in np.arange(4,l.length-3,11.5):
                q=np.array(l.interpolate(t).coords[0])
                if math.hypot(q[0]-cam[0],q[1]-cam[2])>600: last=None;continue
                d=np.array(l.interpolate(t+2).coords[0])-np.array(l.interpolate(t-2).coords[0]);d/=np.hypot(*d);p=q+np.array([-d[1],d[0]])*sg*(w/2+.6)
                if p[1]<4048 or CE.distance(Point(p))<R_+2: last=None;continue
                y=gy(*q)+.4;bx(np.array([p[0],y-.2,p[1]]),11.7,.5,3.2,math.atan2(-d[1],d[0]),(150,146,142));post(p[0],p[1],y);u=(p[0],y+2.9,p[1])
                if last: chain(last,u)
                last=u
        last=None
        for x in np.arange(320,4390,11.5):
            z=3998+sg*40.6
            if abs(x-cam[0])>700: last=None;continue
            if any(l.distance(Point(x,z))<w/2+12 for l,w in OTH): last=None;continue
            y=gy(x,3998)+.4;bx(np.array([x+5.7,y-.2,z]),11.6,.5,3.2,0,(150,146,142));post(x,z,y);q=(x,y+2.9,z)
            if last: chain(last,q)
            last=q
    if math.hypot(cam[0]-cx,cam[2]-cz)<900:
        n=48;last=None;yc=gy(cx,cz)+.35
        for k in range(n+1):
            a=k*2*math.pi/n;x,z=cx+(R_+.8)*math.cos(a),cz+(R_+.8)*math.sin(a)
            if OTH[7 if len(OTH)>7 else -1] and min(l.distance(Point(x,z)) for l,w in OTH)<34: last=None;continue
            bx(np.array([x,yc-.1,z]),3,.5,10.8,-a,(150,146,142));post(x,z,yc);q=(x,yc+2.9,z)
            if last: chain(last,q)
            last=q
        for k in range(40):
            a=k*2*math.pi/40;bx(np.array([cx+r_*math.cos(a),yc+.8,cz+r_*math.sin(a)]),2.2,2,4.95,-a,tuple(np.array((150,146,140))*rs.uniform(.92,1.05)))
        for k in range(9):
            a=k*.7;q=11+(k*37%13);z_=1+(k*17%10)/5;push((lambda g:g)(I*np.array([z_*1.2,z_*.7,z_])+np.array([cx+q*math.cos(a),yc+2,cz+q*math.sin(a)])),shade(I*1.,(118,116,110)))
        for k in range(12): a=k*2*math.pi/12;T_=tube((cx+5*math.cos(a),yc+9,cz+5*math.sin(a)),(cx+5*math.cos(a+.53),yc+9,cz+5*math.sin(a+.53)),.6,.6,6);push(T_,shade(T_,(206,184,136)))
    for x,z,yaw in [q[:3] for q in F['lamp']]:
        if math.hypot(x-cam[0],z-cam[2])<700: y=gy(x,z);bx(np.array([x,y+4,z]),.7,8,.7,0,(74,54,42));bx(np.array([x,y+8.2,z]),2,2.4,2,0,(250,214,150));bx(np.array([x,y+9.7,z]),2.8,.5,2.8,0,(66,70,80))
    for x,z,k_,yaw,s_ in F['bush']:
        if math.hypot(x-cam[0],z-cam[2])<900:
            y=gy(x,z)
            if k_==1: bx(np.array([x,y+1.9*s_,z]),16,3.8*s_,3*s_,math.radians(yaw),(92,122,58))
            else:
                g=np.concatenate([I*(1+.25*rs.rand(*I.shape[:2])[...,None])*np.array([2.4,1.9,2.4])*s_+np.array([x+rs.randn()*1.1,y+1.3*s_,z+rs.randn()*1.1]) for _ in range(3)]);C=shade(g,(88,120,58),.7,.4)
                if k_==3: m=rs.rand(len(g))<.55;C[m]=shade(g[m],(232,150,178),.75,.35)
                push(g,C)
    for x1,z1,x2,z2 in F['lines']:
        if math.hypot(x1-cam[0],z1-cam[2])<1500: bx(np.array([(x1+x2)/2,max(gy(x1,z1),gy(x2,z2))+.42,(z1+z2)/2]),10,.12,.6,math.atan2(z1-z2,x2-x1),(222,214,206))
    for x,z,q_ in F['fall']: # petals in the air
        if math.hypot(x-cam[0],z-cam[2])<170:
            for _ in range(26): c=np.array([x+rs.uniform(-1,1)*q_*.9,gy(x,z)+rs.uniform(1,20),z+rs.uniform(-1,1)*q_*.9]);u_,v_=rs.randn(3)*.16,rs.randn(3)*.16;push(np.array([[c,c+u_,c+v_]]),np.array([[252,214,226.]]))
    TR_=[t for t in F['T']]+[[cx,cz,1,2.9,30,3,2,'old']];OT=list(F['out'])+[[0,0,1,2.9,0,0,0,2,1,1]]
    for n_,t in enumerate(TR_):
        x,z,sp,s,yaw,le,ld,kind=t;o=OT[n_];d=math.hypot(x-cam[0],z-cam[2])
        if d>2300 or (np.array([x,cam[1],z])-cam)@f0_<-30: continue
        tr,lv,sc=TM[sp,n_%4];a=math.radians(yaw);c_,s_=math.cos(a),math.sin(a);R1=np.array([[c_,0,s_],[0,1,0],[-s_,0,c_]]);l=math.radians(le);ax=np.array([math.sin(ld),0,-math.cos(ld)]);K_=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]);R2=np.eye(3)+math.sin(l)*K_*-1+(1-math.cos(l))*K_@K_;M=(R2@R1).T;p0=np.array([x,gy(x,z)-.4,z])
        if d>900: lv,sc=lv[::3],sc[::3]
        c={4:(58,84,58),5:(122,152,82),6:(70,102,66)}.get(sp) or COL[1,o[7]];G_=lv@M*s+p0;c=np.array(c,float)*rs.uniform(.95,1.03);C=shade(G_,c,.74,.34)*sc[:,None];h=(G_[:,:,1].mean(1)-p0[1])/(30*s);C=C*np.clip(.78+.3*h,.72,1.05)[:,None];push(G_,np.clip(C,0,255));T_=tr@M*s+p0
        if d<700: push(T_,shade(T_,BA,.6,.4))
    a=np.concatenate(buf);im=np.frombuffer(subprocess.run(['./zd',str(W),str(Hh)],input=a.tobytes(),stdout=subprocess.PIPE).stdout,np.float32).reshape(Hh,W,3);print(out,len(a));im=np.clip(im,0,255).astype(np.uint8);im=cv2.resize(im,(1600,900),interpolation=cv2.INTER_AREA);cv2.imwrite(out,im,[1,90])
if __name__=='__main__': draw(eval('('+sys.argv[1]+')'),eval('('+sys.argv[2]+')'),float(sys.argv[3]),sys.argv[4])

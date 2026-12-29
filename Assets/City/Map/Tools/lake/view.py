import sys,os,subprocess,pickle,math
os.chdir('/home/claude/sakura');sys.path.insert(0,'/home/claude/sakura');_a=sys.argv;sys.argv=['x']
import see;from see import I,tube,TM,BA,np,cv2,gy,Point,prep,unary_union,LineString
sys.argv=_a;os.chdir('/home/claude/lake');F=pickle.load(open('lake.pkl','rb'));rs=np.random.RandomState(3);WL=44.6;W,Hh=2400,1350
L_=np.array([-.45,.75,.5]);L_/=np.linalg.norm(L_)
cam,tgt,fov,out=np.array(eval('('+sys.argv[1]+')'),float),np.array(eval('('+sys.argv[2]+')'),float),float(sys.argv[3]),sys.argv[4]
f=tgt-cam;f/=np.linalg.norm(f);r=np.cross(f,[0,1,0]);r/=np.linalg.norm(r);u=np.cross(r,f);K=W/2/math.tan(math.radians(fov/2));buf=[]
def push(T,C):
    p=T-cam;z=p@f;zz=np.maximum(z,.1);m=z.min(1)>2;o=np.stack([W/2+K*(p@r)/zz,Hh/2-K*(p@u)/zz,z],2)[m];C=np.asarray(C)[m];d=z.min(1)[m];h=np.clip((d-500)/2600,0,.5)[:,None];C=C*(1-h)+np.array((206,216,230))*h
    s=(o[:,:,0].max(1)>0)&(o[:,:,0].min(1)<W)&(o[:,:,1].max(1)>0)&(o[:,:,1].min(1)<Hh);o,C=o[s],C[s];buf.append(np.concatenate([o.reshape(-1,9),C[:,::-1],np.zeros((len(o),1))],1).astype(np.float32))
def shade(T,c,a=.66,d=.45): n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9;return np.clip(np.array(c,float)*(a+d*np.clip(n@L_,-.25,1))[:,None],0,255)
def bx(c,sx,sy,sz,yaw,col):
    R0=np.array([[math.cos(yaw),0,math.sin(yaw)],[0,1,0],[-math.sin(yaw),0,math.cos(yaw)]]);q=np.array([[i,j,k] for i in(-.5,.5) for j in(-.5,.5) for k in(-.5,.5)])*[sx,sy,sz]@R0.T+np.array(c,float);fs=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)];T=np.array([[q[a[0]],q[a[i]],q[a[i+1]]] for a in fs for i in(1,2)]);push(T,shade(T,col))
def roof(c,w,d,h,yaw,col): # low hip roof
    R0=np.array([[math.cos(yaw),0,math.sin(yaw)],[0,1,0],[-math.sin(yaw),0,math.cos(yaw)]]);b=[(-w/2,0,-d/2),(w/2,0,-d/2),(w/2,0,d/2),(-w/2,0,d/2)];t=[(-w/6,h,0),(w/6,h,0)];T=[(b[0],t[1],b[1]),(b[0],t[0],t[1]),(b[2],t[0],b[3]),(b[2],t[1],t[0]),(b[1],t[1],b[2]),(b[3],t[0],b[0])];T=np.array(T,float)@R0.T+np.array(c,float);push(T,shade(T,col))
X0,Z0,G=F['grid'];ST=unary_union([l.buffer(w/2) for l,w,i,m in F['rd'] if i in F['STREET'] or i=='lake_loop_br1']+[Point(c[0],c[1]).buffer(c[2]) for c in F['CIRC']]);OT=unary_union([l.buffer(w/2) for l,w,i,m in F['rd'] if i not in F['STREET'] and m!='tunnel'])
C=F['CAR'];from shapely.geometry import box
ST=ST.union(box(C[0]-C[2]/2,C[1]-C[3]/2,C[0]+C[2]/2,C[1]+C[3]/2+16));PS,PO,PP=prep(ST),prep(OT),prep(unary_union([p.buffer(4.5) for p in F['paths']]))
isl=F['ISL'];hi=lambda x,z:WL+4.2-max(0,math.hypot(x-isl[0],z-isl[1])-isl[2]+7)**1.5*.25
def g0(x,z):
    d=math.hypot(x-isl[0],z-isl[1]);y=float(gy(min(x,4740),z));return max(y,hi(x,z)) if d<isl[2]+8 else y
S2=np.zeros((1400,1500),np.float32)
for t in F['T']: cv2.circle(S2,(int((t[0]+4600+7)/2),int((t[1]+3300-7)/2)),max(1,int(14*t[3]/2)),1,-1)
S2=cv2.GaussianBlur(S2,(0,0),1.8);lawn=F['glades']
def ground(R0,R1,st):
    g,gc=[],[];n=int(R1//st)+1;bx0,bz0=round(cam[0]/st)*st,round(cam[2]/st)*st
    for i in range(-n,n):
        for j in range(-n,n):
            x,z=bx0+i*st,bz0+j*st;c=(x+st/2,z+st/2);d=math.hypot(c[0]-cam[0],c[1]-cam[2])
            if d>R1 or d<R0-st or abs(x)>4700 or abs(z)>4700 or (np.array([c[0]-cam[0],0,c[1]-cam[2]])@f)<-20: continue
            y=[g0(a,b) for a,b in((x,z),(x+st,z),(x+st,z+st),(x,z+st))]
            if max(y)<WL-.4: continue
            p=Point(c);col=np.array((112,142,76),float)*rs.uniform(.95,1.05);lift=0;a,b=int((c[1]+3300)/2),int((c[0]+4600)/2);s=S2[a,b] if 0<=a<1400 and 0<=b<1500 else 0
            q=min(1,max(0,s*1.1-.35+rs.uniform(-.25,.25)));col=col*(1-q*.55)+np.array((236,200,208))*q*.55
            if PP.contains(p): col=np.array((186,170,140),float)
            if PS.contains(p): col=np.array((204,180,150),float)*rs.uniform(.99,1.01);lift=.4;e=ST.boundary.distance(p);k=max(0,1-e/9)*.6;col=col*(1-k)+np.array((244,206,216))*k
            elif PO.contains(p): col=np.array((86,86,92),float);lift=.4
            col=col*(1-(.2 if lift else .34)*min(1,s));v=[np.array([X,yy+lift,Z]) for (X,Z),yy in zip(((x,z),(x+st,z),(x+st,z+st),(x,z+st)),y)];g+=[(v[0],v[3],v[2]),(v[0],v[2],v[1])];n_=np.cross(v[3]-v[0],v[1]-v[0]);n_=n_/np.linalg.norm(n_);k=.78+.3*max(0,n_@L_);gc+=[col*k]*2
    if g: push(np.array(g),np.array(gc))
ground(0,260,4);ground(260,700,10);ground(700,3000,32)
# water: a plane, the far trees mirrored in it
w_=[];wc=[]
for i in range(-3300,-2030,16):
    for j in range(-2700,-1880,16):
        d=math.hypot(i-cam[0],j-cam[2]);k=min(1,d/900);w_+=[((i,WL,j),(i,WL,j+16),(i+16,WL,j+16)),((i,WL,j),(i+16,WL,j+16),(i+16,WL,j))];wc+=[np.array((74,122,150))*(1-k)+np.array((150,186,212))*k+rs.uniform(-3,3)]*2
push(np.array(w_,float),np.array(wc))
P=lambda x,z:g0(x,z)
RL=unary_union([l for l,w,i,m in F['rd'] if i in F['STREET']])
def post(x,z,y): T=tube((x,y,z),(x,y+3.3,z),.4,.4,7);push(T,shade(T,(34,34,38)));T=I*.55+np.array([x,y+3.6,z]);push(T,shade(T,(34,34,38)))
for l,w,i,m in F['rd']:
    if i not in F['STREET']: continue
    for sg in(-1,1):
        last=None
        for t in np.arange(3,l.length,11.5):
            q=np.array(l.interpolate(t).coords[0])
            if math.hypot(q[0]-cam[0],q[1]-cam[2])>420: last=None;continue
            d=np.array(l.interpolate(min(t+2,l.length)).coords[0])-np.array(l.interpolate(t-2).coords[0]);d/=np.hypot(*d);p=q+np.array([-d[1],d[0]])*sg*(w/2+.6)
            if ST.buffer(-1.5).contains(Point(p)) or (abs(p[0]-C[0])<C[2]/2+4 and abs(p[1]-C[1])<C[3]/2+22): last=None;continue
            y=P(*q)+.4;bx((p[0],y-.1,p[1]),11.8,.5,3,math.atan2(-d[1],d[0]),(158,154,148));post(p[0],p[1],y);e=np.array((p[0],y+3,p[1]))
            if last is not None:
                a=[last*(1-k/5)+e*k/5-[0,(1-(k/2.5-1)**2),0] for k in range(6)]
                for A,B in zip(a,a[1:]): T=tube(A,B,.1,.1,4);push(T,shade(T,(110,110,116)))
            last=e
for p in F['paths']: # lanterns and benches along the paths
    for n,t in enumerate(np.arange(14,p.length,62)):
        q=np.array(p.interpolate(t).coords[0]);d=np.array(p.interpolate(min(t+2,p.length)).coords[0])-q;d/=np.hypot(*d)+1e-9;q=q+np.array([-d[1],d[0]])*7
        if math.hypot(q[0]-cam[0],q[1]-cam[2])<900: y=P(*q);bx((q[0],y+4,q[1]),.7,8,.7,0,(74,54,42));bx((q[0],y+8,q[1]),2,2.4,2,0,(252,218,150));roof((q[0],y+9.2,q[1]),3,3,1,0,(64,70,82))
# island: tea house, bridge, rocks; pagoda; stalls; picnic; boats; small torii
y=WL+4.2;a=math.radians(8);bx((-2866,y+1.2,-2046),42,2.4,30,a,(120,100,80));bx((-2866,y+6.5,-2046),32,9,20,a,(222,208,180))
for i in(-1,0,1): bx((-2866+i*10*math.cos(a),y+6.4,-2046-i*10*math.sin(a)+10.2),7,7,.6,a,(250,232,190))
roof((-2866,y+11,-2046),48,36,8,a,(72,66,62))
bz=np.linspace(-1920,-1966,13);by=[WL+3+6*(1-((k-6)/6)**2) for k in range(13)]
for k in range(12):
    m=((bz[k]+bz[k+1])/2,(by[k]+by[k+1])/2);bx((-2858,m[1],m[0]),11,.8,4.2,0,(196,60,48))
    for s in(-5.4,5.4): bx((-2858+s,m[1]+3.2,m[0]),.6,.6,4.4,0,(206,52,42));bx((-2858+s,m[1]+1.6,m[0]),.7,3.6,.7,0,(206,52,42))
for k in range(34): a=k*.185;q=isl[2]+rs.uniform(-3,2);T=I*np.array([rs.uniform(2,5),rs.uniform(1.5,3),rs.uniform(2,4)])+np.array([isl[0]+q*math.cos(a),WL+.6,isl[1]+q*math.sin(a)]);push(T,shade(T,(128,126,120)))
px,pz=F['PG'];y=P(px,pz);bx((px,y+3,pz),52,6,52,0,(170,164,154))
for k in range(5): bx((px,y+12+k*13,pz),30-k*3,10,30-k*3,0,(198,70,54));roof((px,y+17+k*13,pz),50-k*5,50-k*5,6,0,(66,70,80))
T=tube((px,y+74,pz),(px,y+90,pz),.7,.3);push(T,shade(T,(190,150,80)))
for n,(x,z) in enumerate(F['stalls']):
    y=P(x,z);bx((x,y+1.8,z),10,3.4,4.5,0,(150,104,70));c=[(214,62,52),(238,196,90),(120,170,190)][n%3];bx((x,y+9,z),12,.8,7,0,c);bx((x,y+8,z-3.4),12,1.6,.3,0,(248,240,228))
    for s in(-5,5): bx((x+s,y+5,z),.4,8,.4,0,(110,80,58))
for n,(x,z,a) in enumerate(F['mats']): bx((x,P(x,z)+.25,z),9,.3,7,math.radians(a),[(70,120,200),(214,74,74),(236,190,90)][n%3])
for i in range(5): x,z=-2430+i*14,-1922+i*3;bx((x,WL+.8,z),4.4,1.8,13,.15,(150,104,66));bx((x,WL+1.4,z),3,1.2,10,.15,(96,66,44))
bx((-2402,WL+2.4,-1902),78,.8,6,-.2,(150,118,84))
for i in range(6):
    x,z=-2306+i*5,-2626+i*19;y=P(x,z)
    for s in(-5,5): T=tube((x+s,y,z),(x+s,y+12,z),.55,.5);push(T,shade(T,(206,58,42)))
    bx((x,y+12.4,z),15,1.1,1.2,0,(206,58,42));bx((x,y+9.8,z),11,.8,.8,0,(206,58,42))
COL={1:(252,230,236),2:(248,206,218),3:(238,176,196)}
for n,t in enumerate(F['T']+[[-2897,-2004,1,2.1,40,6,-.6,'old']]):
    x,z,sp,s,yaw,le,ld,kind=t;tn=(F['tint']+[2])[n];d=math.hypot(x-cam[0],z-cam[2])
    if d>2600 or (np.array([x,cam[1],z])-cam)@f<-30: continue
    tr,lv,sc=TM[sp,n%4];wide=np.array([1.28,1,1.28]) if sp<4 else 1;a=math.radians(yaw);R1=np.array([[math.cos(a),0,math.sin(a)],[0,1,0],[-math.sin(a),0,math.cos(a)]]);l=math.radians(le);ax=np.array([math.sin(ld),0,-math.cos(ld)]);K_=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]);R2=np.eye(3)-math.sin(l)*K_+(1-math.cos(l))*K_@K_;M=(R2@R1).T;p0=np.array([x,P(x,z)-.4,z])
    if d>900: lv,sc=lv[::3],sc[::3]
    c=np.array({4:(58,84,58),5:(122,152,82)}.get(sp) or COL[tn],float)*rs.uniform(.95,1.03);G_=(lv*wide)@M*s+p0;hh=(G_[:,:,1].mean(1)-p0[1])/(30*s);X=np.clip(shade(G_,c,.76,.34)*sc[:,None]*np.clip(.8+.28*hh,.74,1.06)[:,None],0,255);push(G_,X)
    T_=(tr*wide)@M*s+p0
    if d<800: push(T_,shade(T_,BA,.6,.4))
a=np.concatenate(buf);im=np.frombuffer(subprocess.run(['./zd',str(W),str(Hh)],input=a.tobytes(),stdout=subprocess.PIPE).stdout,np.float32).reshape(Hh,W,3);im=np.clip(im,0,255).astype(np.uint8);cv2.imwrite(out,cv2.resize(im,(1600,900),interpolation=cv2.INTER_AREA),[1,90]);print(out,len(a))

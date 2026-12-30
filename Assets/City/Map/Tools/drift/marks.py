# Track_Marks: skid marks, rubber film and fine cracks for the drift track, transparent; one picture for bends, one for straights. Plate: 56 studs along (up) x 50 across
import numpy as np,cv2
from scipy.ndimage import gaussian_filter
N=1024;OUT='/home/claude/propswt/Assets/Props/Track_Marks/Export/'
def make(name,seed,bend,pairs):
    r=np.random.RandomState(seed);a=np.zeros((N,N),np.float32);px=N/50;py=N/56
    grain=gaussian_filter(r.randn(N,N),(9,.8));grain/=grain.std()
    for _ in range(pairs):
        x0=r.uniform(8,42);y0=r.uniform(-10,30);L=r.uniform(16,50);slip=r.uniform(-.16,.16) if not bend else r.uniform(-.05,.28);R=r.uniform(75,130);dark=r.uniform(.25,.85);wd=r.uniform(.75,1.15);gap=5.4*np.cos(r.uniform(0,.7))
        t=np.linspace(0,L,90);x=x0+slip*t+(t**2/(2*R) if bend else r.uniform(-.0015,.0015)*t*t);y=56-(y0+t)
        for o in(0,gap):
            if r.rand()<.18 and o: continue
            lay=np.zeros((N,N),np.float32);k=dark*r.uniform(.6,1)
            for i in range(89):
                f=min(1,i/14,(88-i)/22)*k*(1+.25*np.sin(i*.35+x0));cv2.line(lay,(int((x[i]+o)*px*8),int(y[i]*py*8)),(int((x[i+1]+o)*px*8),int(y[i+1]*py*8)),float(max(0,f)),max(1,int(wd*px)),cv2.LINE_AA,3)
            a=1-(1-a)*(1-np.clip(lay,0,1)*.8)
    a=gaussian_filter(a,1.1)*np.clip(.82+.22*grain,.3,1)
    yy,xx=np.mgrid[0:N,0:N]/N;film=.20*np.exp(-((xx-.5)/.26)**2)*np.clip(1+.4*gaussian_filter(r.randn(N,N),30)*60,.3,1.6);a=1-(1-a)*(1-film)
    cr=np.zeros((N,N),np.float32) # fine cracks
    for _ in range(5):
        p=np.array([r.uniform(100,900),r.uniform(100,900)]);d=r.uniform(0,6.28)
        for _ in range(r.randint(20,60)): d+=r.normal(0,.45);q=p+8*np.array([np.cos(d),np.sin(d)]);cv2.line(cr,tuple(p.astype(int).tolist()),tuple(q.astype(int).tolist()),.55,1,cv2.LINE_AA);p=q
    a=np.maximum(a,cr);s=lambda v,m:np.clip(np.minimum(v,1-v)/m,0,1);e=s(xx,.12)*s(yy,.2);e=e*e*(3-2*e);a=np.clip(a*e,0,.88)
    c=np.full((N,N,3),(17,15,15),np.float32);cv2.imwrite(OUT+name,np.dstack([c,a*255]).astype(np.uint8));return a
A=make('Track_Skids_Bend.png',4,True,15);B=make('Track_Skids_Straight.png',7,False,6)
v=np.hstack([(np.array([78,74,72])*(1-q[...,None])+16*q[...,None]) for q in(A,B)]);cv2.imwrite('/tmp/marks.jpg',cv2.resize(v.astype(np.uint8),(1400,700)))

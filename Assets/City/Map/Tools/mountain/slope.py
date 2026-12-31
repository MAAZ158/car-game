import sys;sys.path.insert(0,'/home/claude/kita');sys.argv=['x']
from kbase import *
x0,z0,x1,z1=-4750,-4750,4750,-2520;C=10;nx,nz=(x1-x0)//C,(z1-z0)//C
h=np.array([[gy(x0+i*C,z0+j*C) for i in range(nx)] for j in range(nz)],np.float32);np.save('/home/claude/mtn/h10.npy',h)
g=gaussian_filter(h,2.5);gz,gx=np.gradient(g,C);s=np.hypot(gx,gz)
im=np.zeros((nz,nx,3),np.uint8)
for lo,hi,c in((0,.12,(90,170,60)),(.12,.22,(90,210,160)),(.22,.35,(60,200,230)),(.35,.55,(50,120,230)),(.55,9,(40,40,150))): im[(s>=lo)&(s<hi)]=c
im=cv2.resize(im,None,fx=2,fy=2,interpolation=0);P=lambda p:(int((p[0]-x0)/C*2),int((p[-1]-z0)/C*2))
for lv in range(100,900,50):
    cs,_=cv2.findContours(cv2.resize((g>lv).astype(np.uint8),None,fx=2,fy=2),cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE);cv2.drawContours(im,cs,-1,(0,0,0),1)
for r in R: cv2.polylines(im,[np.array([P(p) for p in r['points']])],False,(255,255,255),max(2,int(r['width']/C*2)))
for x in range(-4500,4750,500): cv2.putText(im,str(x),P((x,-4720)),0,.45,(255,255,255),1);cv2.line(im,P((x,z0)),P((x,z1)),(255,255,255),1)
for z in range(-4500,-2520,500): cv2.putText(im,str(z),P((-4740,z)),0,.45,(255,255,255),1);cv2.line(im,P((x0,z)),P((x1,z)),(255,255,255),1)
cv2.imwrite('/tmp/sl.png',im)

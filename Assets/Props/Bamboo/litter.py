# Bamboo_Litter: fallen bamboo leaves for the ground and the lanes: long narrow leaves, straw to brown, thick in the middle and thin at the edge; see-through between them
import numpy as np,cv2,os
r=np.random.RandomState(8);S=2048;im=np.zeros((S,S,4),np.float32)
C=np.array([(196,170,118),(178,146,92),(150,118,74),(206,186,138),(126,98,64),(158,156,92)],float)
for k in range(1150):
    a,d=r.uniform(0,6.283),abs(r.normal(0,.40))
    if d>.90: continue
    d*=1+.18*np.sin(3*a+1)+.10*np.sin(5*a);x,y=S/2*(1+d*np.cos(a)),S/2*(1+d*np.sin(a));L,W=r.uniform(95,190),r.uniform(9,17);t=r.uniform(0,6.283);b=r.normal(0,.25);u=np.linspace(0,1,15);w=W*np.sin(np.pi*u**.75)**.8;px=x+L*(u-.5);py=y+L*b*(u-.5)**2*2;P=np.r_[np.c_[px,py-w],np.c_[px,py+w][::-1]]-[x,y];R=np.array([[np.cos(t),-np.sin(t)],[np.sin(t),np.cos(t)]]);Q=P@R.T+[x,y]
    if Q.min()<20 or Q.max()>S-20: continue
    c=C[r.randint(6)]*r.uniform(.78,1.08);sh=np.zeros((S,S),np.uint8);cv2.fillPoly(sh,[(Q+[4,7]).astype(int)],255,cv2.LINE_AA);m=sh.astype(np.float32)[...,None]/255*.35;al=im[...,3:];im[...,:3]=im[...,:3]*(1-m*al.clip(0,1));
    lf=np.zeros((S,S),np.uint8);cv2.fillPoly(lf,[Q.astype(int)],255,cv2.LINE_AA);m=lf.astype(np.float32)[...,None]/255;im[...,:3]=im[...,:3]*(1-m)+c*m;im[...,3:]=np.maximum(im[...,3:],m)
    mid=np.c_[px,py]-[x,y];mid=mid@R.T+[x,y];ln=np.zeros((S,S),np.uint8);cv2.polylines(ln,[mid.astype(int)],False,255,2,cv2.LINE_AA);m=ln.astype(np.float32)[...,None]/255*.4;im[...,:3]=im[...,:3]*(1-m)+c*1.18*m
o=cv2.resize(im,(1024,1024),interpolation=cv2.INTER_AREA);rgb=o[...,:3]/np.maximum(o[...,3:],.02);miss=o[...,3]<.03;rgb[miss]=(160,132,86);out=np.dstack([rgb[...,::-1],o[...,3]*255]).clip(0,255).astype(np.uint8)
cv2.imwrite(os.path.dirname(os.path.abspath(__file__))+'/Export/Bamboo_Litter.png',out);print('covered',float((o[...,3]>.5).mean()))

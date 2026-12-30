# Contact_Shadow: soft dark patch for the ground round trunks and rocks (ambient occlusion where they meet the ground). Ragged, darkest in the middle, gone at the edge
import numpy as np,cv2,os
from scipy.ndimage import gaussian_filter
N=512;r=np.random.RandomState(5);y,x=np.mgrid[0:N,0:N]/N*2-1;a=np.arctan2(y,x);d=np.hypot(x,y)
f=lambda s:(lambda q:q/q.std())(gaussian_filter(r.randn(N,N),s,mode='wrap'))
e=.72+.07*np.sin(3*a+1)+.05*np.sin(5*a+2.4)+.035*np.sin(9*a);v=np.clip(1-d/e,0,1);v=v*v*(3-2*v);al=np.clip(.66*v**.8*(1+.10*f(14)+.06*f(4)),0,.68)*np.clip((1-d)/.12,0,1)
o=np.dstack([np.full((N,N),c,float) for c in(16,20,26)]+[al*255]);cv2.imwrite(os.path.dirname(os.path.abspath(__file__))+'/Export/Contact_Shadow.png',o.clip(0,255).astype(np.uint8));print(al.max(),al.mean())

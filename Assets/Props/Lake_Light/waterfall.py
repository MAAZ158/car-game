# Waterfall.png: falling water for beams, transparent, repeats from top to bottom without a seam; soft at both sides
import numpy as np,cv2,os
from scipy.ndimage import gaussian_filter
N=512;r=np.random.RandomState(9);f=lambda a,b:(lambda q:q/q.std())(gaussian_filter(r.randn(N,N),(a,b),mode='wrap'))
s=.55*f(90,3)+.35*f(45,1.6)+.25*f(18,5);a=np.clip(.50+.23*s,0,1);foam=np.clip(.5+.35*f(14,3)+.3*s,0,1)
x=np.linspace(0,1,N);e=np.clip(np.minimum(x,1-x)/.16+.10*gaussian_filter(r.randn(N,N),(30,2),mode='wrap')*30,0,1);a=a*e
c=np.dstack([np.interp(foam,[0,1],[lo,hi]) for lo,hi in((205,255),(190,253),(165,250))]);cv2.imwrite(os.path.dirname(os.path.abspath(__file__))+'/Export/Waterfall.png',np.dstack([c,a*235]).clip(0,255).astype(np.uint8));print(a.mean())

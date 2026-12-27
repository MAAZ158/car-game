import sys,json,math,random;sys.path.insert(0,'/home/claude/mid')
from base import *
import numpy as np
from scipy.ndimage import gaussian_filter,distance_transform_edt
from scipy.interpolate import splprep,splev
from shapely import affinity
from shapely.prepared import prep
X0,Z0,X1,Z1=-2180,-1060,-980,20;C=4;NX,NZ=(X1-X0)//C+1,(Z1-Z0)//C+1
gl={r['id']:r for r in R if r['id']!='kurogane'}
line={i:LineString([(a[0],a[-1]) for a in r['points']]) for i,r in gl.items()}
AR=box(X0-60,Z0-60,X1+60,Z1+60);ex={i:line[i].buffer(gl[i]['width']/2,cap_style=2) for i in gl if line[i].intersects(AR)};EX=unary_union(list(ex.values()))
T=np.array([[gy(X0+a*C,Z0+b*C) for a in range(NX)] for b in range(NZ)])
def mask(P):
    im=np.zeros((NZ,NX),np.uint8)
    for q in getattr(P,'geoms',[P]):
        if q.geom_type=='Polygon' and not q.is_empty:
            cv2.fillPoly(im,[np.round((np.array(q.exterior.coords)-[X0,Z0])/C).astype(int)],1)
            for h in q.interiors: cv2.fillPoly(im,[np.round((np.array(h.coords)-[X0,Z0])/C).astype(int)],0)
    return im.astype(bool)
def spl(P,n=70):
    P=np.array(P,float)
    if len(P)<3: return P
    t,_=splprep(P.T,s=0,k=min(3,len(P)-1));return np.array(splev(np.linspace(0,1,n),t)).T
# hills: distance to the streets that exist decides how high a block may rise
D_=distance_transform_edt(~mask(EX.buffer(15)))*C
def hill(blk,top,slope,cx,cz,rx,rz):
    m=mask(blk);xs=X0+C*np.arange(NX)[None,:];zs=Z0+C*np.arange(NZ)[:,None];e=np.sqrt(((xs-cx)/rx)**2+((zs-cz)/rz)**2);b=np.clip(1.55-e,0,1);b=b*b*(3-2*b)
    return np.where(m,np.minimum(np.minimum(D_*slope,top),top*b),0)
E_=box(-1480,-590,-1060,-85);C_=box(-2060,-600,-1520,-365);Dk=box(-2140,-320,-1520,-85)
up=gaussian_filter(hill(E_,36,.32,-1290,-325,165,150),3)+gaussian_filter(hill(C_,13,.2,-1660,-485,150,80),3)+gaussian_filter(hill(Dk,12,.18,-1850,-200,190,70),3)
HH=gaussian_filter(T,1.5)+up
def H(x,z):
    u,v=(x-X0)/C,(z-Z0)/C;i=min(max(int(u),0),NX-2);j=min(max(int(v),0),NZ-2);a,b=u-i,v-j
    return float((HH[j,i]*(1-a)+HH[j,i+1]*a)*(1-b)+(HH[j+1,i]*(1-a)+HH[j+1,i+1]*a)*b)

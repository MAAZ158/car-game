import json,math,cv2,numpy as np
from shapely.geometry import LineString,Point,Polygon,box
from shapely.ops import unary_union
D='/home/claude/car-game/Assets/City/Map/Data/'
R=json.load(open(D+'roads.json'))['roads'];Mk=json.load(open(D+'markers.json'))
hm=cv2.imread(D+'heightmap_16bit.png',-1).astype(float)/65535*1000-40
def gy(x,z):
    u,v=(x+4750)/4,(z+4750)/4;i,j=int(u),int(v);a,b=u-i,v-j;return (hm[j,i]*(1-a)+hm[j,i+1]*a)*(1-b)+(hm[j+1,i]*(1-a)+hm[j+1,i+1]*a)*b
B=box(-1560,1180,-120,2660);W=box(-1900,1000,250,2850)
def ln(r): return LineString([(p[0],p[2]) for p in r['points']]+([(r['points'][0][0],r['points'][0][2])] if r.get('closed') else []))
rd=[(r,ln(r)) for r in R];near=[(r,l) for r,l in rd if l.intersects(W)]

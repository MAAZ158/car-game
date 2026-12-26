import json,math,pickle,numpy as np,cv2
from shapely.geometry import Polygon,LineString,Point,box
from shapely.ops import unary_union
D='/home/claude/car-game/Assets/City/Map/Data/'
R=json.load(open(D+'roads.json'))['roads'];S=json.load(open(D+'shinbaya_buildings.json'));C=(1979.2,1108.3)
def rect(b):
    w,d,h=S['kit'][b[0]];f=np.array(b[4:6],float);f/=np.hypot(*f);r=np.array([-f[1],f[0]]);c=np.array([b[1],b[3]]);return Polygon([c+r*a*w/2+f*e*d/2 for a,e in((-1,-1),(1,-1),(1,1),(-1,1))])
B=[(b,rect(b)) for b in S['buildings'] if math.hypot(b[1]-C[0],b[3]-C[1])<700]
rd=[(r,LineString([(q[0],q[2]) for q in r['points']])) for r in R]

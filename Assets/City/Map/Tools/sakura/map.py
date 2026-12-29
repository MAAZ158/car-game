import sys;sys.path.insert(0,'/home/claude/kita')
from kbase import *
import pickle
FRD=[(LineString([(p[0],p[-1]) for p in r_0['points']]),r_0['width']) for r_0 in R if r_0['id'] in('sf_1','sf_2','beach_rd')]
F=pickle.load(open('forest.pkl','rb'));S=.42;x0,z0=-120,3800;W,H_=int(4860*S),int(960*S);S2=3
im=np.full((H_*S2,W*S2,3),(96,142,112),np.uint8);s=S*S2;P=lambda c:((np.array(c,float)[:,:2]-[x0,z0])*s).astype(int)
cm=cv2.imread(D+'colormap.png')
for j in range(0,im.shape[0],6):
    for i in range(0,im.shape[1],6):
        x,z=i/s+x0,j/s+z0
        if x<1700 and z>4200:
            p=cm[min(int((z+4750)/4),2374),min(int((x+4750)/4),2374)]
            if p[2]>p[1]: im[j:j+6,i:i+6]=(146,190,208)
        if z>4749 or x>4749 : im[j:j+6,i:i+6]=(60,54,48)
for j in range(F['P'].shape[0]):
    for i in range(F['P'].shape[1]):
        if F['P'][j,i]: cv2.circle(im,(int((i*8-80+4-x0)*s),int((j*8+4030+4-z0)*s)),int(6*s),(188,182,218),-1)
for t in F['trails']: cv2.polylines(im,[P(t.coords)],False,(120,160,186),int(7*s))
for g in getattr(F['road'],'geoms',[F['road']]): cv2.fillPoly(im,[P(r.coords) for r in [g.exterior]+list(g.interiors)],(78,74,70),cv2.LINE_AA)
wm=unary_union([l.buffer(w/2) for l,w in FRD]).intersection(box(-100,4038,4400,4750)).union(box(302,3958,4402,4038))
for g in getattr(wm,'geoms',[wm]): cv2.fillPoly(im,[P(q.coords) for q in [g.exterior]+list(g.interiors)],(142,152,166),cv2.LINE_AA)
cv2.circle(im,tuple(P([F['circ'][:2]])[0]),int(F['circ'][2]*s),(142,152,166),-1,cv2.LINE_AA)
cx,cz,R_,r_=F['circ'];cv2.circle(im,tuple(P([(cx,cz)])[0]),int(r_*s),(92,150,120),-1,cv2.LINE_AA);F['T'].append([cx,cz,1,2.9,0,0,0,'old']);F['out'].append([cx,cz,1,2.9,0,0,0,2,1,1])
r=random.Random(2);C={1:(236,232,250),2:(214,200,246),3:(186,160,232)}
for t,o in sorted(zip(F['T'],F['out']),key=lambda q:q[0][3]):
    c={4:(58,84,54),5:(84,150,120),6:(70,110,74)}.get(t[2]) or C[o[7]];R=15*t[3];p=np.array([t[0],t[1]])
    cv2.circle(im,tuple(P([p+[4,5]])[0]),int(R*s),(78,112,88),-1,cv2.LINE_AA)
    for k in range(7): a=r.uniform(0,6.28);q=R*r.uniform(.3,.62);v=r.uniform(.88,1.06);cv2.circle(im,tuple(P([p+[q*math.cos(a),q*math.sin(a)]])[0]),int(R*r.uniform(.34,.55)*s),tuple(min(255,int(w*v)) for w in c),-1,cv2.LINE_AA)
im=cv2.resize(im,(W,H_),interpolation=cv2.INTER_AREA);from PIL import Image,ImageDraw,ImageFont
im=Image.fromarray(im[:,:,::-1]);d=ImageDraw.Draw(im);f=ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf',20)
for t,x,z in(('Sakura Coast Highway',2300,3950),('forest road',1560,4354),('beach',150,4640),('forest road 2',4150,4470)): d.text(((x-x0)*S,(z-z0)*S),t,font=f,fill='white',stroke_width=3,stroke_fill=(40,40,40),anchor='mm')
im.save('Hanamori_forest_map.jpg',quality=90);print(im.size)

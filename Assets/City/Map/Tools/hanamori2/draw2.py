import sys,pickle,json;sys.path.insert(0,'/home/claude/kita')
from kbase import *
from scipy.ndimage import gaussian_filter
from PIL import Image,ImageDraw,ImageFont
F=pickle.load(open('exp2.pkl','rb'));DD=json.load(open(D+'hanamori_2.json'));X0_,Z0_,X1_,Z1_=3700,-2470,4750,-560;S=1.0;wd,ht=X1_-X0_,Z1_-Z0_
hm=np.array([[float(gy(min(4744,x),z)) for x in range(X0_,X1_+8,8)] for z in range(Z0_,Z1_+8,8)]);hm=gaussian_filter(cv2.resize(hm,(wd,ht),interpolation=cv2.INTER_CUBIC),3);gz,gx=np.gradient(hm);sh=np.clip(1-(gx*.8+gz*.6)*.9,.6,1.35)[...,None]
im=cv2.resize(np.clip(np.array([108,160,136])*sh,0,255).astype(np.uint8),None,fx=1.5,fy=1.5);S=1.5;Q=lambda c:((np.array(c,float)-[X0_,Z0_])*S*16).astype(int)
def poly(P,c):
    for q in getattr(P,'geoms',[P]): cv2.fillPoly(im,[Q(r.coords) for r in[q.exterior]+list(q.interiors)],c,cv2.LINE_AA,4)
def line(l,c,w): cv2.polylines(im,[Q(l.coords)],False,c,int(w*S),cv2.LINE_AA,4)
rd={r['id']:r for r in R if len(r['points'])>1};ln=lambda i:LineString([(a[0],a[-1]) for a in rd[i]['points']])
poly(F['allr'].buffer(2),(214,222,226));poly(F['allr'],(98,96,94))
for i in('h2_1','h2_2','hanamori_rd'): line(ln(i),(112,162,206),rd[i]['width'])
line(F['HP'],(225,232,236),50);line(F['HP'],(112,162,206),44);poly(F['lot'],(112,162,206));poly(F['mouth'],(112,162,206))
for t in F['trs']: line(t,(116,150,176),6)
for g in F['parts']: line(g,(196,198,200),8)
for q in F['PO']: poly(q.buffer(2),(150,156,150));poly(q,(196,168,90))
for f in F['falls']: cv2.line(im,tuple(Q([(f[0],f[1]+12)])[0].tolist()),tuple(Q([(f[0]+2,f[2]-12)])[0].tolist()),(245,240,228),int(9*S),cv2.LINE_AA,4)
poly(F['glade'],(120,188,156));poly(F['D19'].buffer(-8),(140,140,190))
for m in F['mats']: cv2.circle(im,tuple(Q([m[:2]])[0].tolist()),int(4.5*S*16),[(52,58,172),(128,82,58),(160,196,214),(84,122,96)][m[3]],-1,cv2.LINE_AA,4)
C={1:(242,238,250),2:(220,210,247),3:(204,188,242)}
for t in sorted(F['T'],key=lambda t:t[3]):
    k=t[2];r=16*t[3]*(.62 if k in(4,9) else 1);x,z=Q([t[:2]])[0].tolist();c=C[t[7]] if k not in(4,5,9) else {4:(62,94,54),9:(74,112,66),5:(78,142,98)}[k];cv2.circle(im,(x+50,z+65),int(r*S*16),(80,114,98),-1,cv2.LINE_AA,4)
    for j in range(7 if k not in(4,9) else 1): an=j*.9+t[4];q=.5*r if k not in(4,9) else 0;cv2.circle(im,(int(x+q*math.cos(an)*S*16),int(z+q*math.sin(an)*S*16)),int(r*(.56 if k not in(4,9) else 1)*S*16),tuple(int(v*(.94+.06*math.sin(an+2.2))) for v in c),-1,cv2.LINE_AA,4)
img=Image.fromarray(im[:,:,::-1]);s=.64;img=img.resize((int(img.width*s),int(img.height*s)),3);d=ImageDraw.Draw(img);f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',22)
def lab(x,z,t): X,Y=(x-X0_)*1.5*s,(z-Z0_)*1.5*s;b=d.textbbox((X,Y),t,font=f,anchor='mm');d.rounded_rectangle((b[0]-11,b[1]-8,b[2]+11,b[3]+8),11,fill=(196,74,112),outline='white',width=3);d.text((X,Y),t,font=f,fill='white',anchor='mm')
lab(4170,-2140,'Lookout');lab(4100,-1868,'Hairpin road');lab(4355,-1935,'Stepped stream');lab(4150,-1625,'Stone stairs');lab(4235,-1306,'Dealership');lab(4185,-925,'Picnic glade');lab(4447,-1500,'East Highway')
img.save('Hanamori_2_build.jpg',quality=86);print(img.size)

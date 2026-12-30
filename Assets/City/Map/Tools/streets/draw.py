import sys,pickle;sys.path.insert(0,'/home/claude/kita')
from kbase import *
from scipy.ndimage import gaussian_filter
from PIL import Image,ImageDraw,ImageFont
F=pickle.load(open('plan.pkl','rb'));X0_,Z0_,X1_,Z1_=250,3190,4410,4110;S=.96;wd,ht=int((X1_-X0_)*S),int((Z1_-Z0_)*S)
rs=np.random.RandomState(2);n1=gaussian_filter(rs.randn(ht,wd),22);n1/=n1.std();n2=gaussian_filter(rs.randn(ht,wd),6);n2/=n2.std()
w=cv2.resize(np.array([[int(c) for c in r] for r in F['rows']],np.float32),(int(8*len(F['rows'][0])*S),int(8*len(F['rows'])*S)),interpolation=cv2.INTER_LINEAR);H=np.zeros((ht,wd),np.float32);a,b=int((F['BX'][0]-X0_)*S),int((F['BX'][1]-Z0_)*S);h_,w_=min(w.shape[0],ht-b),min(w.shape[1],wd-a);H[b:b+h_,a:a+w_]=w[:h_,:w_]/9*np.clip(.5+.45*n1[b:b+h_,a:a+w_]+.12*n2[b:b+h_,a:a+w_],0,1)*4
gz,gx=np.gradient(H);sh=np.clip(1-(gx*.5+gz*.7)*2.4,.72,1.28)[...,None];im=np.clip(np.array([110,160,138])*sh*(1+.03*n2[...,None]),0,255).astype(np.uint8)
Q=lambda c:((np.array(c,float)-[X0_,Z0_])*S*16).astype(int)
def poly(P,c):
    for q in getattr(P,'geoms',[P]):
        if q.geom_type=='Polygon' and not q.is_empty: cv2.fillPoly(im,[Q(r.coords) for r in[q.exterior]+list(q.interiors)],c,cv2.LINE_AA,4)
rd={r['id']:r for r in R};ln=lambda i:LineString([(q[0],q[-1]) for q in rd[i]['points']])
poly(F['tun'].buffer(-6),(120,128,124));poly(F['allr'].buffer(2.5),(214,220,224));poly(F['allr'],(98,96,94));poly(F['ours'].buffer(1.5),(214,222,228));poly(F['ours'],(112,162,206));cv2.polylines(im,[Q([(302,3998),(4402,3998)])],False,(112,162,206),int(80*S),cv2.LINE_AA,4)
for n,l,w in F['TR']: cv2.polylines(im,[Q(l.coords)],False,(116,150,176),int(w*S),cv2.LINE_AA,4)
poly(F['mouth'],(112,162,206));poly(F['lot'],(112,162,206));L=F['LOT']
for i in range(11): x=L[0]-57+i*11.4;cv2.line(im,tuple(Q([(x,L[1]+3)])[0].tolist()),tuple(Q([(x,L[1]+20)])[0].tolist()),(228,232,236),1,cv2.LINE_AA,4)
poly(F['POND'].buffer(2.5),(120,150,160));poly(F['POND'],(170,168,112));poly(F['POND'].buffer(-9),(150,128,66));poly(F['glade'],(118,184,152))
for p in F['plots']: poly(p.intersection(p),(150,146,186))
C={1:(242,238,250),2:(222,212,247),3:(206,190,242)}
def tree(x,z,k,s,t,turn):
    r=16*s*(.62 if k==4 else 1);px,pz=Q([(x,z)])[0].tolist();c=C[t] if k not in(4,5) else {4:(62,94,54),5:(78,142,98)}[k];cv2.circle(im,(px+45,pz+60),int(r*S*16),(82,116,100),-1,cv2.LINE_AA,4)
    for j in range(7 if k!=4 else 1): an=j*.9+turn;q=.5*r if k!=4 else 0;cv2.circle(im,(int(px+q*math.cos(an)*S*16),int(pz+q*math.sin(an)*S*16)),int(r*(.56 if k!=4 else 1)*S*16),tuple(int(v*(.94+.06*math.sin(an+2.2))) for v in c),-1,cv2.LINE_AA,4)
for t in sorted(F['T'],key=lambda t:t[3]): tree(t[0],t[1],t[2],t[3],t[7],t[4])
import json
for t in json.load(open(D+'hanamori_forest.json'))['trees']:
    if t[1]<4110: tree(t[0],t[1],t[2],t[3]*.95,t[7],t[4])
img=Image.fromarray(im[:,:,::-1]);half=wd//2+30;P=150;out=Image.new('RGB',(half+0,2*ht+P+24),(246,243,238));out.paste(img.crop((0,0,half,ht)),(0,P));out.paste(img.crop((wd-half,0,wd,ht)),(0,P+ht+24));d=ImageDraw.Draw(out)
f=lambda n,b=1:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf'%('-Bold' if b else ''),n)
d.text((30,24),'Hanamori streets',font=f(46),fill=(60,48,56));d.text((32,90),'Loose sakura groups between Hanamori Forest Road and the coast highway. Top: west half. Below: east half.',font=f(23,0),fill=(105,92,100))
def lab(x,z,t):
    for ox,oy,lo,hi in((0,P,0,half),(wd-half,P+ht+24,wd-half,wd)):
        px=(x-X0_)*S
        if lo+60<px<hi-60:
            X,Y=px-ox,(z-Z0_)*S+oy;b=d.textbbox((X,Y),t,font=f(25),anchor='mm');d.rounded_rectangle((b[0]-13,b[1]-9,b[2]+13,b[3]+9),12,fill=(196,74,112),outline='white',width=3);d.text((X,Y),t,font=f(25),fill='white',anchor='mm')
lab(F['GL'][0],F['GL'][1]-64,'Old tree glade');lab(F['PC'][0],F['PC'][1]-72,'Moon pond');lab(L[0]+10,L[1]+48,'Car meet');lab(1860,3868,'Dealership');lab(2500,3842,'Dealership');lab(1000,4000,'Sakura Coast Highway');lab(3600,4000,'Sakura Coast Highway');lab(3960,3905,'Dealership')
out.save('Hanamori_streets_plan.jpg',quality=88);print(out.size)

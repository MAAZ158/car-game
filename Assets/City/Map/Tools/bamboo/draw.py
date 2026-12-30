import sys;sys.path.insert(0,'/home/claude/kita');sys.argv=['x']
from kbase import *
import pickle
from PIL import Image,ImageDraw,ImageFont
out,N,J,nid=pickle.load(open('/home/claude/bam/plan.pkl','rb'))
x0,z0,x1,z1=-1120,-2680,1620,-1540;s=.8*2;W,H=int((x1-x0)*s),int((z1-z0)*s);P=lambda x,z:((x-x0)*s,(z-z0)*s)
rn=np.random.RandomState(4);nz=gaussian_filter(rn.randn(H//4,W//4),9);nz=cv2.resize(nz/nz.std(),(W,H))
hh=np.array([[gy(x0+a*8,z0+b*8) for a in range((x1-x0)//8+1)] for b in range((z1-z0)//8+1)]);gz,gx=np.gradient(gaussian_filter(hh,1.5),8);sh=cv2.resize(np.clip(1+gx*1.2+gz*1.5,.7,1.3),(W,H))
im=np.dstack([(np.array(c)[None,None]+nz[...,None]*np.array([4,6,3])) for c in [(58,84,52)]]).reshape(H,W,3)*sh[...,None];im=Image.fromarray(im.clip(0,255).astype(np.uint8));d=ImageDraw.Draw(im)
def road(q,w,col,edge): 
    p=[P(a,b) for a,b in q]
    for wd,c in((w+7,edge),(w,col)):
        d.line(p,fill=c,width=int(wd*s),joint='curve')
        for e in(p[0],p[-1]): r=wd*s/2;d.ellipse([e[0]-r,e[1]-r,e[0]+r,e[1]+r],fill=c)
ex=[(LineString([(p[0],p[-1]) for p in r['points']]),r['width']) for r in R if r['id'] not in('spur','ic1_ramp') and LineString([(p[0],p[-1]) for p in r['points']]).intersects(box(x0,z0,x1,z1))]
sp=[(k,x,z,r) for k,x,z,r in [('torii',-20,-2610,60),('tea',-560,-2215,52),('pond',-330,-2015,0),('well',330,-1895,40),('park',620,-2240,0),('meet',150,-1710,0),('market',-560,-1740,0)]]
LN=[(LineString(q[:,[0,2]]),w) for i,w,q in out]
clear=[(520,-2205,46,30),(-430,-1720,62,28),(330,-1885,0,0),(-20,-2590,70,48),(1000,-1840,34,34),(-430,-2250,48,34)]
# bamboo: clumps grown by noise, thick right beside the lanes
allr=unary_union([l.buffer(w/2+9) for l,w in LN+ex]);pr=prep(allr);D3=box(-360,-2115,-230,-1975)
ngh=prep(unary_union([l.buffer(w/2+44) for l,w in LN]))
area=prep(box(-905,-2650,1330,-1665));cnt=0
kir=box(1330,-9999,9999,0);tr=[]
for _ in range(60000):
    x,z=rn.uniform(x0,x1),rn.uniform(z0,z1);p=Point_=__import__('shapely').geometry.Point(x,z)
    if not area.contains(p) or pr.contains(p) or D3.contains(p) or any(rx and ((x-a)/rx)**2+((z-b)/rz)**2<1 for a,b,rx,rz in clear): continue
    n=nz[int((z-z0)*s),int((x-x0)*s)];near=ngh.contains(p);r=13 if near else 17+4*max(0,-n)
    tr.append((x,z,r,n,near))
grid={};keep=[]
for t in tr:
    k=(int(t[0]//24),int(t[1]//24))
    if all((t[0]-u[0])**2+(t[1]-u[1])**2>(t[2])**2 for a in(-1,0,1) for b in(-1,0,1) for u in grid.get((k[0]+a,k[1]+b),[])): grid.setdefault(k,[]).append(t);keep.append(t)
print('clumps',len(keep),'beside lanes',sum(t[4] for t in keep))
for l,w in [(LineString([(470,-2300),(490,-2255),(520,-2205)]),24),(LineString([(-430,-1720),(-425,-1650)]),24)]: road(l.coords,w,(214,186,140),(96,88,70))
for l,w in LN: road(l.coords,w,(214,186,140),(96,88,70))
for l,w in ex: road(l.coords,w,(150,148,140),(112,112,108))
for a,b,rx,rz in clear:
    if rx: p=P(a,b);d.ellipse([p[0]-rx*s,p[1]-rz*s,p[0]+rx*s,p[1]+rz*s],fill=(186,176,140))
ov=Image.new('RGBA',im.size);o=ImageDraw.Draw(ov)
for x,z,r,n,near in sorted(keep,key=lambda t:t[1]):
    g=rn.randint(-14,15);c=(112+g+int(8*n),150+g,64+g//2) if rn.rand()>.06 else (176,164,88);R_=r*.72*s;p=P(x,z)
    o.ellipse([p[0]-R_+4,p[1]-R_+6,p[0]+R_+4,p[1]+R_+6],fill=(20,34,18,110))
    for k in range(9): a=k*.7+x;u=R_*1.15;o.line([p,(p[0]+u*np.cos(a),p[1]+u*np.sin(a))],fill=(*c,255),width=6)
    o.ellipse([p[0]-R_*.6,p[1]-R_*.6,p[0]+R_*.6,p[1]+R_*.6],fill=(min(c[0]+16,255),min(c[1]+18,255),c[2]+10,255))
im=Image.alpha_composite(im.convert('RGBA'),ov);d=ImageDraw.Draw(im)
S=[(p[0],p[-1]) for p in [r for r in R if r['id']=='spur'][0]['points']];ov=Image.new('RGBA',im.size);o=ImageDraw.Draw(ov);o.line([P(*q) for q in S],fill=(190,190,200,150),width=int(70*s));im=Image.alpha_composite(im,ov);d=ImageDraw.Draw(im)
q=P(-294.9,-2048);d.rectangle([q[0]-55*s,q[1]-60*s,q[0]+55*s,q[1]+60*s],fill=(225,205,170),outline=(80,60,40),width=5)
# stairs on foot (dashes) and red gates
def foot(L,red=False):
    l=LineString(L);n=int(l.length/13)
    for k in range(n+1):
        a=l.interpolate(k*13);b=l.interpolate(min(k*13+1,l.length));t=np.arctan2(b.y-a.y,b.x-a.x)+np.pi/2;p=P(a.x,a.y);r=9*s*(1 if red else .7);d.line([p[0]-r*np.cos(t),p[1]-r*np.sin(t),p[0]+r*np.cos(t),p[1]+r*np.sin(t)],fill=(200,62,40) if red else (238,232,215),width=8 if red else 5)
foot([(-20,-2465),(-40,-2510),(-20,-2550)],True)
for L in ([(-640,-2310),(-650,-2230),(-600,-2170)],[(420,-2300),(440,-2250),(420,-2205)],[(-330,-1900),(-300,-1850),(-310,-1800)],[(420,-1950),(400,-1880),(420,-1800)],[(1040,-1920),(1030,-1880)]): foot(L)
F=lambda n:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',n)
def tag(n,x,z):
    p=P(x,z);d.ellipse([p[0]-27,p[1]-27,p[0]+27,p[1]+27],fill=(250,246,232),outline=(30,30,30),width=4);d.text(p,str(n),font=F(32),fill=(20,20,20),anchor='mm')
for n,x,z in[(1,-20,-2600),(2,-430,-2250),(3,520,-2205),(4,-430,-1720),(5,1000,-1840),(6,-294.9,-2048),(7,1300,-1915),(8,680,-2090)]: tag(n,x,z)
def txt(t,x,z,n=30,a=0):
    p=P(x,z);w=d.textlength(t,font=F(n));d.text(p,t,font=F(n),fill=(255,255,255),anchor='mm',stroke_width=4,stroke_fill=(25,35,25))
txt('Bamboo Lane',150,-2212,34);txt('Kirigaoka',1500,-1990,38);txt('Upper lanes',-700,-2580,40);txt('Lower lanes',-820,-1820,34)
out_=Image.new('RGB',(W,H+250),(28,32,28));out_.paste(im.convert('RGB'),(0,130));d=ImageDraw.Draw(out_)
d.text((40,30),'Bamboo forest: a web of narrow lanes',font=F(64),fill=(250,246,232))
d.text((40,H+150),'1 shrine with red gates   2 tea house   3 hidden car meet   4 night stalls   5 old well   6 dealership   7 link to Kirigaoka   8 expressway (overhead)',font=F(36),fill=(250,246,232))
d.text((40,H+200),'sand = new lanes for cars     white steps = stairs, on foot only     grey = roads that exist',font=F(30),fill=(200,205,190))
out_.resize((1600,int(1600*(H+250)/W)),Image.LANCZOS).save('/home/claude/bam/Bamboo_lanes_plan.jpg',quality=90)

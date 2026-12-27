from lanes import *
import pickle,cairocffi as c
random.seed(12)
H=kbase.H;OFFX,OFFZ=2000,1000
pol=Polygon;hard=unary_union([EX.buffer(15),CAR.buffer(5),FOOT.buffer(3)])
# places
place={}
def A(k,g): place[k]=g
A('lookout',TOPP);A('inn',box(-1405,-372,-1343,-318));A('salon',box(-1420,-262,-1372,-200));A('arcade',box(-1598,-734,-1538,-666))
A('temple',box(-1640,-592,-1556,-540));A('tea',box(-1905,-985,-1690,-855).difference(CAR.buffer(8)));A('plum',box(-1960,-180,-1800,-95).difference(hard));A('dealer',box(-1770,-795,-1645,-668));A('bath',box(-1470,-985,-1395,-905));A('music',box(-1215,-985,-1100,-880));A('play',box(-1370,-740,-1318,-690));A('market',box(-1475,-835,-1395,-635))
D20=(-1707,-729)
res=unary_union([place[k].buffer(6) for k in('lookout','inn','salon','tea','plum','dealer','bath','music','play','temple','arcade')])
yk=LineString(next(p for n,w,p,k in L if n=='yokocho'))
bs=[tuple(map(float,t.split(',')[:5])) for t in open('osm_kita.txt').read().split()]
HO=[]
def add(q,k,h):
    if any(q.intersection(o[0]).area>.1*q.area for o in HO): return False
    HO.append((q,k,h));return True
R_=lambda x,z,w,d,a=0:affinity.rotate(box(x-w/2,z-d/2,x+w/2,z+d/2),a)
sp=[(R_(-1374,-346,58,46,0),'inn',58),(R_(-1396,-232,34,28,0),'salon',20),(R_(-1569,-700,50,60),'arcade',40),(R_(-1600,-569,50,42),'temple',36),(R_(-1428,-946,58,60),'bath',34),(R_(-1158,-932,84,76),'music',36),(R_(-1800,-925,42,30),'tea',18),(R_(-1283,-352,20,20),'tower',74),(R_(-1707,-752,54,60),'dealer',36)]
for q,k,h in sp: HO.append((q,k,h))
# tiny bars on both sides of the lantern alley
t=8
while t<yk.length-8:
    p,q=yk.interpolate(t),yk.interpolate(t+1);nx,nz=-(q.y-p.y),(q.x-p.x);ang=math.degrees(math.atan2(q.y-p.y,q.x-p.x))
    for s in(-1,1):
        w,d=random.uniform(13,18),random.uniform(16,24);b=R_(p.x+nx*s*(6.5+d/2),p.y+nz*s*(6.5+d/2),w,d,ang+random.uniform(-3,3))
        if not b.intersects(EX.buffer(13)) and not b.intersects(CAR.buffer(3)): add(b,'bar',random.choice([15,20,24]))
    t+=random.uniform(17,21)
n0=len(HO)
for x,z,w,d,a in bs:
    q=R_(x-OFFX,z-OFFZ,w-1.5,d-1.5,a)
    if q.intersects(res) or not box(-2075,-1000,-1055,-75).contains(q.centroid): continue
    f=q.difference(hard)
    if f.is_empty or f.area<q.area*.55: continue
    if f.geom_type!='Polygon': f=max(f.geoms,key=lambda t:t.area)
    f=f.minimum_rotated_rectangle
    if f.intersects(hard.buffer(-1.5)) or f.area<230: continue
    e=np.hypot(*np.diff(np.array(f.exterior.coords)[:3],axis=0).T);
    if max(e)>74:continue
    near=LineString(gl['kita_3']['points'] and [(a[0],a[-1]) for a in gl['kita_3']['points']]).distance(f);k='shop' if near<75 else random.choice(['wood','wood','wood','white','flat'])
    add(f,k,random.choice([30,36,42]) if k=='shop' else random.choice([20,22,24,30]) if k!='flat' else random.choice([33,40]))
print('real buildings',len(HO)-n0)
# fill gaps along car lanes and stairs, irregular
n1=len(HO)
for n,w,p,k in L+[(i,gl[i]['width']+22,np.array(line[i].intersection(box(-2060,-1000,-1060,-70)).coords) if line[i].intersection(box(-2060,-1000,-1060,-70)).geom_type=='LineString' else np.array([(0,0),(1,1)]),'old') for i in('kita_1','kita_2','kita_3','kita_r1','drift_loop','market_st')]:
    l=LineString(p);t=random.uniform(12,25)
    if n=='yokocho': continue
    while t<l.length-8:
        a,b=l.interpolate(t),l.interpolate(t+1);nx,nz=-(b.y-a.y),(b.x-a.x);ang=math.degrees(math.atan2(b.y-a.y,b.x-a.x))
        for s in(-1,1):
            if random.random()<.8:
                W_,D2=random.uniform(20,32),random.uniform(22,32);o=w/2+random.uniform(5,11)+D2/2+(4 if k=='old' else 0);q=R_(a.x+nx*s*o,a.y+nz*s*o,W_,D2,ang+random.uniform(-5,5))
                if q.intersects(hard.buffer(-1)) or q.intersects(res) or not box(-2075,-1000,-1058,-72).contains(q): continue
                if all(q.distance(o_[0])>2.5 for o_ in HO): HO.append((q,random.choice(['wood','wood','white','wood']) if k!='old' else random.choice(['shop','wood','flat','white']),random.choice([19,22,26,30])))
        t+=random.uniform(24,44)
print('added',len(HO)-n1,'all',len(HO))
pr0=prep(box(-2075,-1000,-1058,-72).difference(unary_union([hard,res])))
m0=len(HO)
for _ in range(9000): # second rows behind, off any grid
    if len(HO)-m0>=62: break
    x,z=random.uniform(-2060,-1070),random.uniform(-990,-85);q=R_(x,z,random.uniform(20,32),random.uniform(20,32),random.choice([0,0,random.uniform(0,90)]))
    if pr0.contains(q) and all(q.distance(o[0])>random.choice([5,9,14]) for o in HO): HO.append((q,random.choice(['wood','wood','white','flat']),random.choice([19,22,26])))
print('second row',len(HO)-m0,'all',len(HO))
BU=unary_union([o[0] for o in HO]);solid=unary_union([hard,BU.buffer(3),place['lookout'],place['music'].buffer(-60) if 0 else pol()])
pond=[]
def blob(x,z,rx,rz,j=.18,n=10):
    p=[(x+rx*(1+random.uniform(-j,j))*math.cos(t),z+rz*(1+random.uniform(-j,j))*math.sin(t)) for t in np.linspace(0,6.283,n,endpoint=False)];return Polygon(spl(p+[p[0]],70)).buffer(0)
pond.append(blob(-1850,-915,34,22));pond.append(blob(-1900,-140,24,15));PO=unary_union(pond)
trees=[];pr=prep(unary_union([solid,PO.buffer(3)]))
def tr(x,z,k,s,gap=13):
    if pr.contains(Point(x,z)) or solid.distance(Point(x,z))<2 or any(math.hypot(x-t[0],z-t[1])<gap for t in trees): return
    trees.append((x,z,k,s))
def many(n,bx,ks,gap=13,s=(.6,.95)):
    m=len(trees)
    for _ in range(n*14):
        if len(trees)-m>=n: break
        tr(random.uniform(bx[0],bx[2]),random.uniform(bx[1],bx[3]),random.choice(ks),random.uniform(*s),gap)
many(75,(-1440,-520,-1110,-130),[1,1,2,2,4]);many(24,place['tea'].bounds,[2,2,4,1]);many(22,(-1965,-190,-1790,-92),[5,5,5,2],12,(.5,.75));many(16,(-1625,-600,-1520,-535),[4,2,1]);many(150,(-2070,-1000,-1062,-78),[1,1,2,4,3],15,(.45,.75))
pickle.dump(dict(HO=HO,trees=trees,pond=pond,place=place),open('plan.pkl','wb'))
# ---------------- plan picture
S=1.36;PW=600;x0,x1,z0,z1=-2110,-1030,-1040,-20;W,Hh=int((x1-x0)*S)+PW,int((z1-z0)*S);su=c.ImageSurface(c.FORMAT_RGB24,W,Hh);g=c.Context(su)
hx=[[H(x0+i/S*4,z0+j/S*4) for i in range(int((x1-x0)*S/4)+1)] for j in range(int(Hh/4)+1)];hx=np.array(hx);gyz,gx_=np.gradient(hx);sh=np.clip(1-(gx_*.9+gyz*.9)*.16,.55,1.35)
lo,hi=30,70;tt=np.clip((hx-lo)/(hi-lo),0,1)[...,None];col=(np.array([104,134,82])*(1-tt)+np.array([170,176,112])*tt)*sh[...,None]
im=cv2.resize(np.clip(col,0,255).astype(np.uint8),(int((x1-x0)*S),Hh),interpolation=cv2.INTER_CUBIC);buf=np.zeros((Hh,W,4),np.uint8);buf[:,:im.shape[1],0]=im[...,2];buf[:,:im.shape[1],1]=im[...,1];buf[:,:im.shape[1],2]=im[...,0]
su=c.ImageSurface.create_for_data(bytearray(buf.tobytes()),c.FORMAT_RGB24,W,Hh);g=c.Context(su)
def P(q,col,al=1,ln=None,lw=1):
    for p in getattr(q,'geoms',[q]):
        if p.geom_type!='Polygon' or p.is_empty: continue
        g.new_path()
        for rg in [p.exterior]+list(p.interiors):
            for i,(x,z) in enumerate(rg.coords): (g.line_to if i else g.move_to)((x-x0)*S,(z-z0)*S)
            g.close_path()
        g.set_source_rgba(*[v/255 for v in col],al)
        if ln: g.fill_preserve();g.set_source_rgb(*[v/255 for v in ln]);g.set_line_width(lw);g.stroke()
        else: g.fill()
cs=cv2.findContours
for lv in range(38,70,5):
    m_=(cv2.resize(hx.astype(np.float32),(im.shape[1],Hh),interpolation=cv2.INTER_CUBIC)>lv).astype(np.uint8)
    for k in cs(m_,cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE)[0]:
        if len(k)<120: continue
        g.new_path();[(g.line_to if i else g.move_to)(*map(float,q[0])) for i,q in enumerate(k[::4])];g.close_path();g.set_source_rgba(.2,.25,.12,.28);g.set_line_width(1);g.stroke()
P(EX.buffer(13),(166,162,154));P(CAR.buffer(3),(176,170,158));P(CAR,(98,90,86));P(EX,(52,54,60))
for n,w,p,k in L:
    l=LineString(p)
    if k=='car': continue
    P(l.buffer(w/2,cap_style=2),(196,184,162) if k=='stairs' else (150,120,96),1,(120,110,96))
    if k=='stairs':
        for t in np.arange(3,l.length,5): a,b=l.interpolate(t),l.interpolate(t+.5);d=math.hypot(b.x-a.x,b.y-a.y);nx,nz=-(b.y-a.y)/d*w/2,(b.x-a.x)/d*w/2;g.new_path();g.move_to((a.x+nx-x0)*S,(a.y+nz-z0)*S);g.line_to((a.x-nx-x0)*S,(a.y-nz-z0)*S);g.set_source_rgba(.35,.3,.25,.8);g.set_line_width(1);g.stroke()
g.set_dash([10,8]);
for o in(-13,13):
    q=TUN.parallel_offset(o,'left');g.new_path();[(g.line_to if i else g.move_to)((x-x0)*S,(z-z0)*S) for i,(x,z) in enumerate(q.coords)];g.set_source_rgb(1,.86,.5);g.set_line_width(2.4);g.stroke()
g.set_dash([])
P(place['lookout'].intersection(TOPP),(186,176,156),1,(90,80,70));P(place['play'],(212,186,136));P(place['salon'],(204,190,164),1,(120,110,96));P(place['temple'].difference(hard),(190,182,160))
P(box(-1330,-300,-1230,-266),(110,106,104))
for i in range(9): P(R_(-1323+i*11,-284,9,18),(120,116,114),1,(220,216,206),.7)
P(PO.buffer(3),(166,158,132));P(PO,(74,130,142))
CO=dict(wood=(112,84,66),white=(206,200,186),flat=(170,160,146),shop=(150,104,74),bar=(140,72,52),inn=(172,72,46),salon=(214,150,150),arcade=(110,80,170),temple=(92,110,112),bath=(90,120,140),music=(80,70,96),tea=(120,96,60),tower=(196,60,46),dealer=(214,204,184))
for q,k,h in HO:
    P(affinity.translate(q,h*.16,h*.2),(12,14,18),.4);P(q,CO[k],1,(34,30,30));r=np.array(q.minimum_rotated_rectangle.exterior.coords)[:4]
    if k in('flat','music','tower','dealer'): continue
    if np.hypot(*(r[1]-r[0]))<np.hypot(*(r[2]-r[1])): r=np.roll(r,1,axis=0)
    a,b=(r[0]+r[3])/2,(r[1]+r[2])/2;g.new_path();g.move_to((a[0]-x0)*S,(a[1]-z0)*S);g.line_to((b[0]-x0)*S,(b[1]-z0)*S);g.set_source_rgba(.05,.05,.08,.6);g.set_line_width(1.5);g.stroke()
T3={1:((52,98,50),(88,138,70)),2:((168,62,40),(210,98,58)),3:((86,124,58),(134,166,84)),4:((38,82,48),(64,112,62)),5:((196,110,140),(232,160,184))}
for x,z,k,s in trees: P(Point(x+3,z+4).buffer(11*s),(12,16,12),.3)
for x,z,k,s in trees: a,b=T3[k];P(blob(x,z,11*s,11*s,.12,8),a);P(blob(x-2,z-2.5,6.6*s,6.6*s,.15,7),b)
def lam(pts):
    for x,z in pts: P(Point(x,z).buffer(4.4),(255,190,90),.35);P(Point(x,z).buffer(1.9),(255,224,150))
for n,w,p,k in L:
    l=LineString(p)
    for t in np.arange(8,l.length,14 if k!='car' else 46):
        a,b=l.interpolate(t),l.interpolate(t+.5);d=math.hypot(b.x-a.x,b.y-a.y) or 1
        for s in((-1,1) if k!='car' else (1,)): lam([(a.x-(b.y-a.y)/d*s*(w/2+1.5),a.y+(b.x-a.x)/d*s*(w/2+1.5))])
def tx(s,x,y,sz,b=0,col=(1,1,1)): g.new_path();g.select_font_face('DejaVu Sans',0,b);g.set_font_size(sz);g.set_source_rgb(*col);g.move_to(x,y);g.show_text(s);g.new_path()
def num(n,X,Y,r):
    g.new_path();g.arc(X,Y,r,0,7);g.set_source_rgb(.78,.2,.16);g.fill_preserve();g.set_source_rgb(1,1,1);g.set_line_width(2.2);g.stroke();g.select_font_face('DejaVu Sans',0,1);g.set_font_size(r*1.05);e=g.text_extents(str(n));tx(str(n),X-e[2]/2-e[0],Y+r*.38,r*1.05,1)
IT=[('Lantern stairs','wide stone stairs straight up the hill','',(-1452,-318)),('Hillside inn','five wooden floors, every window lit','',(-1374,-346)),('Lookout and fire tower','parking on top, view over the city lights','',(-1270,-330)),('Hill road','winds up one side and fast down','the other, for drift races',(-1160,-190)),('Old tunnel','brick, lanterns; a chase goes straight','through the hill',(-1190,-444)),('Retro arcade','three open floors of machines,','neon on old wood, by the crossing',(-1569,-700)),('Cozy salon','warm little hair salon in a quiet','courtyard halfway up the stairs',(-1396,-216)),('Lantern alley','tiny bars, just wide enough to walk','or for one brave driver',(-1440,-720)),('Temple','on the main slope, red gate','',(-1600,-569)),('Tea garden','pond, red bridge, tea house, maples','',(-1836,-890)),('Plum garden','little pond, pink trees','',(-1890,-120)),('Bath house','tall chimney, tiled roof, steam','',(-1428,-946)),('Live music hall','small stage, blank posters','',(-1158,-932)),('Dealership','stands here already','',(-1707,-729))]
for k,(a,b,d,(x,z)) in enumerate(IT,1): num(k,(x-x0)*S,(z-z0)*S,18)
px=(x1-x0)*S;g.rectangle(px,0,PW,Hh);g.set_source_rgb(.11,.09,.11);g.fill();G=(.84,.8,.78)
tx('Kita',px+34,72,48,1);tx('The lantern hill, after a real old quarter in Tokyo',px+34,106,18.5,0,G);y=156
for k,(a,b,d,_) in enumerate(IT,1):
    num(k,px+52,y+2,17);tx(a,px+86,y+9,22,1)
    for j,t in enumerate([t for t in(b,d) if t]): tx(t,px+86,y+35+j*23,17.5,0,G)
    y+=48+23*sum(1 for t in(b,d) if t)
y+=4
for col,t in(((52,54,60),'street that exists already'),((98,90,86),'new road'),((196,184,162),'stairs, on foot only')):
    g.rectangle(px+34,y,40,16);g.set_source_rgb(*[v/255 for v in col]);g.fill();tx(t,px+86,y+14,17);y+=29
tx('Streets and buildings: © OpenStreetMap contributors (ODbL)',px+34,Hh-20,14.5,0,(.62,.6,.62))
su.write_to_png('/tmp/kp.png');cv2.imwrite('Kita_plan.jpg',cv2.imread('/tmp/kp.png'),[1,89]);print(W,Hh)

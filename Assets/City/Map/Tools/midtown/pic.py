from lay import *;import cairocffi as c,math
SC=.62;x0,z0=-400,530;W_,H_=1303,int(2210*SC)
im=c.ImageSurface(c.FORMAT_RGB24,W_,H_+56);g=c.Context(im);g.set_source_rgb(.15,.16,.19);g.paint();g.translate(0,56)
OX=int((W_-760*SC)/2)-230
def pa(q):
    for p in getattr(q,'geoms',[q]):
        if p.geom_type!='Polygon' or p.is_empty: continue
        for rg in [p.exterior]+list(p.interiors):
            for i,(x,z) in enumerate(rg.coords): (g.line_to if i else g.move_to)(OX+(x-x0)*SC,(z-z0)*SC)
            g.close_path()
def fill(q,col,line=None):
    pa(q);g.set_source_rgb(*[v/255 for v in col]);g.fill_preserve() if line else g.fill()
    if line: g.set_source_rgb(*[v/255 for v in line]);g.set_line_width(1);g.stroke()
V=box(-400,530,360,2740)
fill(V,(70,82,74));fill(walk.intersection(V),(150,156,166));fill(A.difference(walk),(104,110,120));fill(roads.intersection(V),(56,60,70));fill(LA,(76,82,96));fill(cut.intersection(V),(34,30,52))
fill(box(343,530,360,2740),(250,180,40));fill(lot,(255,140,40))
COL=dict(Landmark=(120,225,255),Twin=(90,170,240),Gate=(150,120,235),Exchange=(240,205,120),Slab=(70,120,175),Step=(60,95,150),Round=(105,150,190),Office=(196,204,214),Low=(160,166,176),Garage=(110,140,210))
for k,q in zones:
    fill(q,(206,212,220)) if k=='plaza' else fill(q,(76,82,96)) if k=='drive' else None
for k,x,z,f in items:
    w,d,_=KIT[k]
    if k=='Twin':
        r=(-f[1],f[0]);fill(rect(x,z,f,70,16),(190,220,250));[fill(rect(x+r[0]*s*65,z+r[1]*s*65,f,60,60),COL[k],(24,28,38)) for s in(-1,1)]
    elif k=='Gate': fill(rect(x,z,f,w,d),COL[k],(24,28,38));fill(rect(x,z,f,30,d),(76,82,96))
    else: fill(rect(x,z,f,w,d),COL[k],(24,28,38))
p=Point(*RC);fill(p.buffer(26),(120,190,225));fill(p.buffer(17),(235,240,246));fill(p.buffer(7),(120,225,255))
for x in range(-258,-40,30):
    for z in(1334,1494): fill(Point(x,z).buffer(6),(90,150,100))
def edge(q,lw=2.2):
    pa(q);g.set_source_rgb(.62,.88,1);g.set_line_width(lw);g.stroke()
zz=dict((k,q) for k,q in zones)
fill(zz['ramp'],(84,90,104));edge(zz['ramp']);fill(zz['ring'],(62,68,82));edge(zz['ring'],3)
for a in range(0,360,12):
    if 20<a%360<340 and not 150<a<152: 
        q=math.radians(a);g.set_source_rgba(1,1,1,.8);g.set_line_width(1);[g.move_to(OX+(RC[0]+math.cos(q)*52-x0)*SC,(RC[1]+math.sin(q)*52-z0)*SC),g.line_to(OX+(RC[0]+math.cos(q)*64-x0)*SC,(RC[1]+math.sin(q)*64-z0)*SC),g.stroke()]
fill(zz['walk'],(196,226,246));edge(zz['walk'],1.2)
def T_(t,x,z,sz=15,left=False):
    g.save();g.translate(OX+(x-x0)*SC,(z-z0)*SC);g.select_font_face('DejaVu Sans',0,1);g.set_font_size(sz);e=g.text_extents(t);dx=0 if left else -e[2]/2;g.set_source_rgba(.07,.08,.1,.88);g.rectangle(dx-6,-sz*.85,e[2]+12,sz*1.35);g.fill();g.set_source_rgb(1,1,1);g.move_to(dx,sz*.2);g.show_text(t);g.restore()
def tag(t,x,z,y):                         # label on the right side with a line
    X=OX+(400+395)*SC;Yy=(y-z0)*SC;g.set_source_rgba(1,1,1,.8);g.set_line_width(1.4);g.move_to(OX+(x-x0)*SC,(z-z0)*SC);g.line_to(X-8,Yy);g.stroke();g.set_source_rgb(1,1,1);g.arc(OX+(x-x0)*SC,(z-z0)*SC,4,0,7);g.fill();T_(t,395,y,15,True)
gt=[i for i in items if i[0]=='Garage'];ex=[i for i in items if i[0]=='Exchange'];lk=[i for i in items if i[0]=='Landmark']
tag('1 Sky tower with helipad, the highest',lk[0][1],lk[0][2],1080);tag('2 Glass ring over the plaza: drive up, park at the glass',-100,1460,1500);tag('3 Twin towers with sky bridges, drive under them',160,1330,1290)
tag('Curved glass walkway to the twin towers',60,1384,1395);tag('Ramp up to the ring',-84,1300,1190);ex and tag('4 Exchange with a light band',ex[0][1],ex[0][2],1790)
tag('5 Gate tower: a road goes through it',150,2180,2170)
if gt: tag('6 Car park',gt[0][1],gt[0][2],2050)
tag('Ramp of the Ginmon tunnel (already there)',200,1940,1935);tag('D22 dealership',121,2771-50,2700);tag('New shortcuts between the towers',150,2300,2320);tag('Elevated ring road, Shinbaya behind it',351,800,800)
g.identity_matrix();g.set_source_rgb(.07,.08,.1);g.rectangle(0,0,W_,56);g.fill();g.set_source_rgb(1,1,1);g.select_font_face('DejaVu Sans',0,1);g.set_font_size(23);g.move_to(18,36);g.show_text('Midtown: layout seen from above (Ginmon is on the left)')
im.write_to_png('/tmp/a.png')

import pickle;from base import *;from lay import rect,walk,roads
items,zones,KIT,bl,plots=pickle.load(open('lay.pkl','rb'))
import cairocffi as c
S=.98;x0,z0=-1590,1045;W_,H_=int(1330*S),int(1660*S)
su=c.ImageSurface(c.FORMAT_RGB24,W_,H_+60);g=c.Context(su);g.set_source_rgb(.17,.18,.2);g.paint();g.translate(0,60)
def pa(q):
    for p in getattr(q,'geoms',[q]):
        if p.geom_type!='Polygon' or p.is_empty: continue
        for rg in [p.exterior]+list(p.interiors):
            for i,(x,z) in enumerate(rg.coords): (g.line_to if i else g.move_to)((x-x0)*S,(z-z0)*S)
            g.close_path()
def fill(q,col,line=None):
    pa(q);g.set_source_rgb(*[v/255 for v in col]);g.fill_preserve() if line else g.fill()
    if line: g.set_source_rgb(*[v/255 for v in line]);g.set_line_width(1);g.stroke()
A=box(x0,z0,x0+1330,z0+1660)
fill(walk.intersection(A),(196,186,168));fill(roads.intersection(A),(62,65,73))
for b in bl: fill(b.intersection(A),(112,104,94))
COL=dict(Flagship=(250,240,220),Lantern=(255,176,84),Boutique=(214,160,120),Townhouse=(196,132,96),Salon=(240,226,196),ArcShop=(214,160,120),Office=(150,156,170),Department=(190,140,200),Clock=(255,226,120),Hotel=(120,190,180),Theatre=(210,80,90),Garage=(110,140,210),Cafe=(230,230,220))
for k,q in zones: fill(q,{'arcade':(110,190,215),'garden':(92,140,86),'forecourt':(120,116,112)}[k])
gd=[q for k,q in zones if k=='garden'][0].centroid;fill(gd.buffer(22),(196,188,172));fill(gd.buffer(14),(90,170,220))
fc=[q for k,q in zones if k=='forecourt'][0].centroid;fill(Point(fc.x,fc.y).buffer(38),(62,65,73));fill(Point(fc.x,fc.y).buffer(20),(92,140,86));fill(Point(fc.x,fc.y).buffer(9),(90,170,220))
for p in plots: fill(p.intersection(A),(255,140,40))
for k,x,z,f in items:
    if k in('Flagship','Hotel','Theatre','Clock'):
        w,d,_=KIT[k];n=np.array(f)*1.;fill(rect(x+n[0]*(d/2+5),z+n[1]*(d/2+5),f,8,10),(200,24,34))
    fill(rect(x,z,f,*KIT[k][:2]),COL[k],(50,46,44))
dl=[l for r,l in near if r['id']=='ginmon_dori'][0]
for side in(-1,1):                                    # golden ginkgo trees along Ginmon Dori
    o=dl.parallel_offset(39,'left' if side<0 else 'right')
    for s in np.arange(0,o.length,34):
        p=o.interpolate(s)
        if -1480<p.x<-345 and all(l.distance(p)>r['width']/2+16 for r,l in near if r['mode']=='ground' and r['id'] not in('ginmon_dori','nishi_2','midtown_2')): fill(p.buffer(6),(250,205,50))
def T(t,x,z,sz=15,col=(1,1,1),bg=True,ang=0):
    g.save();g.translate((x-x0)*S,(z-z0)*S);g.rotate(ang);g.select_font_face('DejaVu Sans',c.FONT_SLANT_NORMAL,c.FONT_WEIGHT_BOLD);g.set_font_size(sz);e=g.text_extents(t)
    if bg: g.set_source_rgba(.08,.08,.1,.85);g.rectangle(-e[2]/2-6,-sz*.85,e[2]+12,sz*1.35);g.fill()
    g.set_source_rgb(*col);g.move_to(-e[2]/2,sz*.2);g.show_text(t);g.restore()
TZ=[i[2] for i in items if i[0]=='Theatre'][0]
T('GINMON DORI',-690,1546,17,(1,.86,.45),False);T('Market Street',-930,1950,15,(1,1,1),False,1.44);T('Ginmon Back Street',-1180,2350,15,(1,1,1),False);T('Central Avenue',-1330,1165,14,(1,1,1),False)
for t,x,z in(('1 Clock corner',-900,1668),('2 Theatre',-650,TZ),('3 Glass arcade',-760,1822),('4 Garden + fountain',-735,2275),('5 Grand hotel',-612,2535),('forecourt',-612,2393),('6 Car park',-1300,2470),('D07 dealership',-1106,2248),('D08 dealership',-412,1307),('7 Quiet side streets',-1240,2092)): T(t,x,z,14)
g.identity_matrix();g.set_source_rgb(.09,.08,.09);g.rectangle(0,0,W_,60);g.fill();g.set_source_rgb(1,1,1);g.select_font_face('DejaVu Sans',0,1);g.set_font_size(24);g.move_to(18,38);g.show_text('Ginmon, premium version: layout seen from above')
su.write_to_png('/tmp/a.png')

import pickle
from lay import *
import cairocffi as c
X0,X1,Z0,Z1=-4750,-2040,2380,3960;S=1500/(X1-X0);W_,H_=1500,int((Z1-Z0)*S)
su=c.ImageSurface(c.FORMAT_RGB24,W_,H_);g=c.Context(su);g.set_antialias(c.ANTIALIAS_BEST)
def P(q,col,al=1,line=None):
    for p in getattr(q,'geoms',[q]):
        if p.geom_type!='Polygon': continue
        for rg in[p.exterior]+list(p.interiors):
            for i,(x,z) in enumerate(rg.coords): (g.line_to if i else g.move_to)((x-X0)*S,(z-Z0)*S)
            g.close_path()
        g.set_source_rgba(*[v/255 for v in col],al)
        if line: g.fill_preserve();g.set_source_rgba(*[v/255 for v in line]);g.set_line_width(1);g.stroke()
        else: g.fill()
P(box(-5000,2000,-1500,4500),(104,124,74));P(farm,(112,96,62));P(Polygon(sand+[(-1500,4200),(-1500,5000),(-5000,5000),(-5000,3830)]),(206,186,140))
P(Polygon([(x,z+260) for x,z in sand]+[(-1500,5000),(-5000,5000)]),(52,104,150))
yard=unary_union([q.buffer(26) for q,i in zip(geo,items) if i[0] not in('Tree','Pylon')]).buffer(14).buffer(-22).intersection(land);P(yard,(142,136,126))
P(walk,(166,162,154));P(road,(46,48,54));P(TRACK.buffer(5),(84,72,62));P(plots,(196,58,48))
COL=dict(Hall=(150,82,56),Furnace=(190,92,50),Chimney=(196,60,50),Silos=(206,202,192),Tank=(218,214,204),Columns=(122,140,160),Sphere=(236,232,222),Cooling=(196,192,186),Turbine=(98,108,124),Workshop=(74,104,106),ScrapCrane=(222,172,52),Crusher=(222,172,52),YardCrane=(222,172,52),Coils=(156,160,168),Coal=(44,42,44),Water=(150,120,96),Tree=(62,112,52),Mast=(255,226,150),Drift=(60,60,66),Diner=(214,66,54),Fuel=(236,232,222),Cube=(150,90,120),Tyres=(28,28,32),Pallets=(168,130,86),Pylon=(90,94,100))
for (n,x,z,a),q in zip(items,geo):
    col=COL.get(n) or random.choice([(190,70,56),(70,106,160),(206,170,70),(150,154,160),(90,130,96)]);
    if n in('Hall','Furnace','Chimney','Silos','Tank','Columns','Sphere','Cooling','Turbine','Workshop','Diner','Tree','Water'): P(affinity.translate(q,6 if n!='Tree' else 3,8 if n!='Tree' else 4),(20,20,24),.35)
    P(q,col,1,(40,38,38) if n!='Tree' else None)
    if n in('Tank','Sphere','Cooling','Chimney','Furnace'): P(Point(x,z).buffer(SZ[n][0]*.28),tuple(int(v*.82) for v in col) if n!='Cooling' else (70,70,74))
    if n=='Drift':
        for r_ in(50,34):
            g.arc((x-X0)*S,(z-Z0)*S,r_*S,0,6.3);g.set_source_rgb(.1,.1,.1);g.set_line_width(2);g.stroke()
for q in pg: P(q.buffer(-4),(64,150,150),1,(30,60,60))
g.select_font_face('DejaVu Sans',0,1)
def T(t,x,z,sz=15):
    g.set_font_size(sz);e=g.text_extents(t);X=(x-X0)*S-e[2]/2;Y_=(z-Z0)*S;g.set_source_rgba(.05,.06,.1,.88);g.rectangle(X-7,Y_-sz,e[2]+14,sz*1.45);g.fill();g.set_source_rgb(1,1,1);g.move_to(X,Y_);g.show_text(t)
if __name__=='__main__':
    for t,x,z in(('Steelworks',-4130,2750),('Steel yard',-3990,3060),('Refinery',-3400,2790),('Oil tanks',-3430,3075),('Scrapyard',-4140,3400),('Power station',-3500,3340),('Gas works',-3040,3470),('Drift pad and diner',-2560,3425),('Truck depot',-2760,2735),('Lorry park',-2760,2990),('West works',-4600,2960),('Coast works',-3640,3775),('Dealership',-4192,3103),('Dealership',-2940,3250),('Coast highway',-3420,3632)): T(t,x,z)
    su.write_to_png('/tmp/top.png')

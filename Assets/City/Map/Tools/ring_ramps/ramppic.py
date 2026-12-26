from ramp1 import *
import cairocffi as c
SC=1.15;X0,X1,Z0,Z1=250,1010,150,1330;W_,H_=874,int((Z1-Z0)*SC)
su=c.ImageSurface(c.FORMAT_RGB24,W_,H_+56);g=c.Context(su);g.set_source_rgb(.15,.16,.19);g.paint();g.translate(0,56)
def pa(q):
    for p in getattr(q,'geoms',[q]):
        if p.geom_type!='Polygon' or p.is_empty: continue
        for rg in [p.exterior]+list(p.interiors):
            for i,(x,z) in enumerate(rg.coords): (g.line_to if i else g.move_to)((x-cx+650-X0)*SC,(z-cz+650-Z0)*SC)
            g.close_path()
def fill(q,col,line=None,w=1):
    pa(q);g.set_source_rgb(*[v/255 for v in col]);g.fill_preserve() if line else g.fill()
    if line: g.set_source_rgb(*[v/255 for v in line]);g.set_line_width(w);g.stroke()
V=box(*im(X0,Z0),*im(X1,Z1));fill(V,(96,102,112))
fill(gr.intersection(V),(54,58,68))
_,h1=test('on',on,15,75.1,0,36);_,h2=test('off',off,75.1,15.5,24,0);gone={(x[1],x[2]) for x in h1+h2}
for b,q in B:
    if q.intersects(V): fill(q.intersection(V),(232,86,74) if (round(b[1]),round(b[3])) in gone else (128,140,170),(30,32,40))
el=unary_union([l.buffer(r['width']/2) for r,l in rd if r['mode']=='elevated' and l.distance(Point(*C))<900]).intersection(V)
ring=Point(*C).buffer(239,64).difference(Point(*C).buffer(165,64))
fill(el,(196,160,84));fill(ring,(214,174,92),(200,235,255),3)
def grad(l,col):
    n=60
    for i in range(n):
        from shapely.ops import substring
        fill(substring(l,l.length*i/n,min(l.length,l.length*(i+1.2)/n)).buffer(W/2,cap_style='flat'),col)
    pa(l.buffer(W/2,cap_style='flat'));g.set_source_rgb(.8,.94,1);g.set_line_width(3);g.stroke()
grad(on,(84,190,130));grad(off,(90,150,240))
def arrow(l,s,back=False):
    p,q=l.interpolate(s),l.interpolate(s+4);a=math.atan2(q.y-p.y,q.x-p.x);x,y=(p.x-cx+650-X0)*SC,(p.y-cz+650-Z0)*SC;g.save();g.translate(x,y);g.rotate(a);g.set_source_rgb(1,1,1);g.move_to(13,0);g.line_to(-7,-9);g.line_to(-7,9);g.close_path();g.fill();g.restore()
for l in(on,off):
    for s in np.arange(50,l.length-30,85): arrow(l,s)
for a in range(0,360,45):
    l=LineString([pol(a+i,214) for i in range(0,12)]);arrow(l,10)
def T(t,x,y,sz=17):
    g.select_font_face('DejaVu Sans',0,1);g.set_font_size(sz);e=g.text_extents(t);x,y=(x-X0)*SC,(y-Z0)*SC;g.set_source_rgba(.07,.08,.1,.9);g.rectangle(x-7,y-sz,e[2]+14,sz*1.55);g.fill();g.set_source_rgb(1,1,1);g.move_to(x,y);g.show_text(t)
T('Ramp UP to the ring',570,1090);T('Ramp DOWN to the street',455,300);T('Shinbaya crossing',578,655);T('Glass ring',760,470);T('Red: these buildings go',262,190,15);T('Sky Tower',880,780,14);T('Station',800,945,14)
g.identity_matrix();g.set_source_rgb(.07,.08,.1);g.rectangle(0,0,W_,56);g.fill();g.set_source_rgb(1,1,1);g.select_font_face('DejaVu Sans',0,1);g.set_font_size(21);g.move_to(18,36);g.show_text('Two ramps for the glass ring over the crossing ')
su.write_to_png('/tmp/a.png')

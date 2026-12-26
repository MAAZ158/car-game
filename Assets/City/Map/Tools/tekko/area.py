import sys;sys.path.insert(0,'/home/claude/mid')
from base import *
import cairocffi as c
X0,X1,Z0,Z1=-4750,-1900,1500,4300;S=.5
bx=box(X0,Z0,X1,Z1)
W_,H_=int((X1-X0)*S),int((Z1-Z0)*S)
cm=cv2.imread(D+'colormap.png');px=lambda v:int((v+4750)/4)
im=cv2.resize(cm[px(Z0):px(Z1),px(X0):px(X1)],(W_,H_))
h=hm[px(Z0):px(Z1),px(X0):px(X1)];im[cv2.resize((h<4).astype(np.uint8),(W_,H_))>0]=(150,100,40)
cv2.imwrite('/tmp/bg.png',im);s=c.ImageSurface.create_from_png('/tmp/bg.png');g=c.Context(s);g.select_font_face('DejaVu Sans',0,1);g.set_font_size(13)
for r,l in rd:
    if not l.intersects(bx): continue
    for q in getattr(l.intersection(bx),'geoms',[l.intersection(bx)]):
        if q.geom_type!='LineString': continue
        for i,(x,z) in enumerate(q.coords): (g.line_to if i else g.move_to)((x-X0)*S,(z-Z0)*S)
        g.set_source_rgb(*((.95,.6,.2) if r['mode']!='ground' else (.15,.15,.18)));g.set_line_width(r['width']*S);g.stroke()
        p=q.interpolate(.5,normalized=True);g.set_source_rgb(1,1,1);g.move_to((p.x-X0)*S-20,(p.y-Z0)*S);g.show_text(r['id'])
def w(o,p):
    if isinstance(o,dict):
        if 'pos' in o and bx.contains(Point(o['pos'][0],o['pos'][2])):
            x,z=o['pos'][0],o['pos'][2];g.set_source_rgb(1,.2,.2);g.rectangle((x-X0)*S-(27 if 'size' in o else 4),(z-Z0)*S-(27 if 'size' in o else 4),54 if 'size' in o else 8,54 if 'size' in o else 8);g.fill();print(p,o.get('id'),o.get('district'),round(x),round(z))
        for k,v in o.items(): w(v,p+'/'+k)
    elif isinstance(o,list):
        for q in o: w(q,p)
w(Mk,'')
for x in range(-4500,-1900,500): g.set_source_rgb(1,1,0);g.move_to((x-X0)*S,14);g.show_text(str(x))
for z in range(1500,4300,500): g.move_to(2,(z-Z0)*S+12);g.show_text(str(z))
s.write_to_png('/tmp/area.png')
print([[round(gy(x,z)) for x in range(-4700,-1900,200)] for z in range(1600,4300,200)])

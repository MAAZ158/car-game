import re
s=open('area.py').read();s=s[:s.index("for r,l in rd:")].replace("X0,X1,Z0,Z1=-4750,-1900,1500,4300;S=.5","X0,X1,Z0,Z1=-4620,-2020,2380,3760;S=1400/2600")
s=s.replace("/tmp/bg.png","/tmp/bg2.png")
exec(s)
def R(x0,z0,x1,z1,col,al=.85,line=None):
    g.rectangle((x0-X0)*S,(z0-Z0)*S,(x1-x0)*S,(z1-z0)*S)
    if line: g.set_source_rgb(*line);g.set_line_width(4);g.set_dash([12,8]);g.stroke();g.set_dash([])
    else: g.set_source_rgba(*[v/255 for v in col],al);g.fill()
Z=[(-4275,2668,-3755,2905,(150,84,58),'STEELWORKS'),(-3680,2668,-3165,2905,(110,130,150),'REFINERY'),(-4110,2975,-3755,3155,(170,130,60),'STEEL YARD'),(-3680,2975,-3180,3155,(120,140,150),'OIL TANKS'),
(-4415,3225,-3750,3575,(130,90,120),'SCRAPYARD'),(-3685,3225,-3310,3575,(110,120,110),'POWER'),(-3075,2668,-2455,2830,(90,110,150),'TRUCK DEPOT'),(-3085,2902,-2460,3085,(80,100,140),'LORRY PARK'),(-2785,3205,-2210,3575,(80,130,110),'DRIFT PAD, DINER')]
for a in Z: R(*a[:4],a[4])
def road(pts,w,c_):
    for i,(x,z) in enumerate(pts): (g.line_to if i else g.move_to)((x-X0)*S,(z-Z0)*S)
    g.set_source_rgb(*c_);g.set_line_width(w*S);g.stroke()
for r,l in rd:
    q=l.intersection(bx)
    for h_ in getattr(q,'geoms',[q]):
        if h_.geom_type=='LineString': road(h_.coords,r['width'],(.15,.15,.18))
for p in([(-3716,3190),(-3716,3600)],[(-2822,3130),(-2822,3600)]): road(p,44,(.95,.7,.2))
for x,z in((-4192,3098),(-2940,3244)): R(x-55,z-60,x+55,z+60,(200,50,45),1)
def T(t,x,z,sz=17,ctr=True,abs_=False):
    g.set_font_size(sz);e=g.text_extents(t);X,Y_=((x,z) if abs_ else ((x-X0)*S,(z-Z0)*S));X-=e[2]/2 if ctr else 0;g.set_source_rgba(.05,.06,.1,.85);g.rectangle(X-7,Y_-sz,e[2]+14,sz*1.45);g.fill();g.set_source_rgb(1,1,1);g.move_to(X,Y_);g.show_text(t)
for a in Z: T(a[5],(a[0]+a[2])/2,(a[1]+a[3])/2+8)
T('Dealership',-4192,3110,12);T('Dealership',-2940,3256,12);T('Coast highway',-3500,3630,13);T('Farmland stays',-3500,2470,14)
g.set_line_width(4);g.set_source_rgb(1,1,1);g.set_dash([14,9]);g.rectangle((-4335-X0)*S,(2606-Z0)*S,1960*S,(3214-2606)*S);g.stroke();g.set_dash([])
T('Old size: inside the white line',-2700,2592,13);T('New street',-3716,3560,12);T('New street',-2822,3480,12)
s.write_to_png('/tmp/u0.png')

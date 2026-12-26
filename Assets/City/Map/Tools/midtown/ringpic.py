# the glass ring seen from the street: simple perspective of rings
import cairocffi as c,math,random
random.seed(2);W,H=1303,660;su=c.ImageSurface(c.FORMAT_RGB24,W,H);g=c.Context(su)
p=c.LinearGradient(0,0,0,H);p.add_color_stop_rgb(0,.02,.04,.12);p.add_color_stop_rgb(.7,.15,.2,.34);g.set_source(p);g.paint()
cam=(0,34,-235);F=820
def P(x,y,z): d=z-cam[2];return (W/2+(x-cam[0])*F/d,330-(y-cam[1]-6)*F/d)
def poly(ps,q,a=1):
    for i,v in enumerate(ps): (g.line_to if i else g.move_to)(*P(*v))
    g.close_path();g.set_source_rgba(*[v/255 for v in q],a);g.fill()
def ln_(ps,q,w,a=1):
    for i,v in enumerate(ps): (g.line_to if i else g.move_to)(*P(*v))
    g.set_source_rgba(*[v/255 for v in q],a);g.set_line_width(w);g.stroke()
def glow(x,y,z,r,q,a):
    X,Y=P(x,y,z);p=c.RadialGradient(X,Y,0,X,Y,r);v=[t/255 for t in q];p.add_color_stop_rgba(0,*v,a);p.add_color_stop_rgba(1,*v,0);g.set_source(p);g.arc(X,Y,r,0,7);g.fill()
poly([(-900,0,-150),(900,0,-150),(900,0,1500),(-900,0,1500)],(44,50,64));poly([(-260,.1,-120),(260,.1,-120),(260,.1,150),(-260,.1,150)],(150,158,172))
def tower(x,z,w,d,h):
    for f,(a,b) in((0,(x-w/2,x+w/2)),):
        poly([(a,0,z),(b,0,z),(b,h,z),(a,h,z)],(26,40,66));sx=b if x<0 else a;poly([(sx,0,z),(sx,0,z+d),(sx,h,z+d),(sx,h,z)],(17,27,46))
        n=int(w//6);y=24
        while y<h-6:
            if random.random()<.2: poly([(a+1,y,z-.1),(b-1,y,z-.1),(b-1,y+4,z-.1),(a+1,y+4,z-.1)],(196,222,246),.85)
            else:
                for i in range(n):
                    if random.random()<.4: u=a+1+i*(w-2)/n;poly([(u,y,z-.1),(u+(w-2)/n-1,y,z-.1),(u+(w-2)/n-1,y+4,z-.1),(u,y+4,z-.1)],random.choice([(196,222,246),(214,232,248),(255,226,184)]),.85)
            y+=7
        poly([(a-1,1,z-.2),(b+1,1,z-.2),(b+1,17,z-.2),(a-1,17,z-.2)],(255,234,202),.92);poly([(a-3,17,z-3),(b+3,17,z-3),(b+3,19.5,z-3),(a-3,19.5,z-3)],(226,230,236));ln_([(a-3,17,z-3),(b+3,17,z-3)],(150,205,255),2.4);ln_([(a,h,z),(b,h,z)],(150,205,255),2.4)
for t in((-210,330,70,60,190),(190,360,60,60,240),(275,300,64,60,150),(-300,260,60,60,130),(-20,175,92,70,420),(110,250,54,50,170),(-120,300,50,50,240)): tower(*t)
A,B,Y=52,84,30
def arc(r,y,a0,a1,n=60): return [(math.cos(a0+(a1-a0)*i/n)*r,y,math.sin(a0+(a1-a0)*i/n)*r) for i in range(n+1)]
def half(a0,a1,front):
    poly(arc(B,Y-3,a0,a1)+arc(A,Y-3,a1,a0),(120,128,142));
    for i in range(9):
        a=a0+(a1-a0)*(i+.5)/9;glow(math.cos(a)*68,Y-3.2,math.sin(a)*68,16,(214,234,255),.9)
    poly(arc(B,Y,a0,a1)+arc(A,Y,a1,a0),(58,64,78))
    for r in((A,B) if front else (B,A)):
        poly(arc(r,Y-3,a0,a1)+arc(r,Y+1.4,a1,a0),(214,220,228));ln_(arc(r,Y-3,a0,a1),(150,205,255),3)
        poly(arc(r,Y+1.4,a0,a1)+arc(r,Y+8,a1,a0),(170,205,235),.22);ln_(arc(r,Y+8,a0,a1),(232,240,248),2.6)
        for i in range(25): v=arc(r,0,a0,a1,24)[i];ln_([(v[0],Y+1.4,v[2]),(v[0],Y+8,v[2])],(190,204,220),1.2)
for a in(.35,1.2,1.95,2.8): x,z=math.cos(a)*72,math.sin(a)*72;poly([(x-3,0,z),(x+3,0,z),(x+3,Y-3,z),(x-3,Y-3,z)],(196,204,214))
def car(x,y,z,q,s=1):
    poly([(x-11*s,y+1,z),(x+11*s,y+1,z),(x+11*s,y+3.6*s,z),(x+4*s,y+4.6*s,z),(x-10*s,y+4.6*s,z)],q);poly([(x-7*s,y+4.4*s,z),(x+4*s,y+4.4*s,z),(x+.5*s,y+7*s,z),(x-4.5*s,y+7*s,z)],(24,30,44))
    for d in(-6.5,6.5): X,Yy=P(x+d*s,y+1.6*s,z);g.set_source_rgb(.05,.05,.07);g.arc(X,Yy,2*s*F/(z-cam[2]),0,7);g.fill()
    glow(x+11*s,y+3,z,20,(230,240,255),.6)
half(0,math.pi,False);car(-34,Y,62,(200,30,36));car(4,Y,68,(236,238,242));car(40,Y,58,(36,110,220))
glow(0,14,0,120,(120,200,255),.35)
for r,y in((20,.3),(13,3)): poly(arc(r,y,0,2*math.pi),(222,228,236))
for k in range(5): ln_([(math.cos(t/12+k*1.25)*(9-t*.13),3+t*.42,math.sin(t/12+k*1.25)*(9-t*.13)) for t in range(56)],(150,215,255),3.2)
for a in(-.35,-1.2,-1.95,-2.8): x,z=math.cos(a)*72,math.sin(a)*72;poly([(x-3,0,z),(x+3,0,z),(x+3,Y-3,z),(x-3,Y-3,z)],(206,214,224))
half(-math.pi,0,True);car(-105,0,-90,(240,190,40),1.05);car(92,0,-100,(30,32,40),1.05)
g.set_source_rgb(.07,.08,.1);g.rectangle(0,0,W,50);g.fill();g.set_source_rgb(1,1,1);g.select_font_face('DejaVu Sans',0,1);g.set_font_size(22);g.move_to(18,33);g.show_text('New: the glass ring over the plaza (sketch)')
su.write_to_png('/tmp/c.png')

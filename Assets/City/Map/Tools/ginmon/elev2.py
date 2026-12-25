import cairocffi as c,random,math
random.seed(5);W,H=1303,640;su=c.ImageSurface(c.FORMAT_RGB24,W,H);g=c.Context(su);k=2.6;B=535
def col(q,a=1): g.set_source_rgba(*[v/255 for v in q],a)
def R(x,y,w,h,q,a=1): col(q,a);g.rectangle(x*k,B-(y+h)*k,w*k,h*k);g.fill()
def G(x,y,w,h,q1,q2):
    p=c.LinearGradient(0,B-(y+h)*k,0,B-y*k);p.add_color_stop_rgb(0,*[v/255 for v in q1]);p.add_color_stop_rgb(1,*[v/255 for v in q2]);g.set_source(p);g.rectangle(x*k,B-(y+h)*k,w*k,h*k);g.fill()
p=c.LinearGradient(0,0,0,H);p.add_color_stop_rgb(0,.03,.04,.12);p.add_color_stop_rgb(.85,.16,.12,.2);g.set_source(p);g.paint()
MA,MS,BR,BL,DB,WA=(238,226,204),(196,180,156),(176,122,62),(226,170,96),(74,46,28),(255,206,138)
def glow(x,y,r,q,a):
    p=c.RadialGradient(x*k,B-y*k,0,x*k,B-y*k,r*k);v=[t/255 for t in q];p.add_color_stop_rgba(0,*v,a);p.add_color_stop_rgba(1,*v,0);g.set_source(p);g.paint()
def marble(x,y,w,h):
    G(x,y,w,h,MS,MA);g.save();g.rectangle(x*k,B-(y+h)*k,w*k,h*k);g.clip();col((140,124,104),.4);g.set_line_width(.8)
    for i in range(int(w*h/160)+2):
        a,b=x+random.random()*w,y+random.random()*h;g.move_to(a*k,B-b*k)
        for j in range(4): a+=random.uniform(-3,7);b+=random.uniform(-6,6);g.line_to(a*k,B-b*k)
        g.stroke()
    g.restore()
def panel(x,y,w,h):                                   # glowing perforated bronze
    G(x,y,w,h,(112,68,32),(140,86,40));g.save();g.rectangle(x*k,B-(y+h)*k,w*k,h*k);g.clip()
    yy=y+1
    while yy<y+h+1:
        xx=x+random.random()*2
        while xx<x+w+1:
            r=random.uniform(.5,1.15);col((255,random.randint(204,236),random.randint(140,186)));g.save();g.translate((xx+random.uniform(-.4,.4))*k,B-(yy+random.uniform(-.4,.4))*k);g.scale(1,random.uniform(.7,1.2));g.arc(0,0,r*k,0,7);g.restore();g.fill();xx+=2.7
        yy+=2.5
    g.restore();g.set_line_width(2);col(BL);g.rectangle(x*k,B-(y+h)*k,w*k,h*k);g.stroke()
def glass(x,y,w,h,n,car=None):
    G(x,y,w,h,(255,226,176),(255,196,120))
    if car: cars(x+w/2-10,y+1.2,car,.85)
    for i in range(n+1): R(x+i*(w-.5)/n,y,.5,h,BR)
    R(x,y+h-.6,w,.6,BR)
def cars(u,y,q,s=1):
    def P(a,b): return ((u+a*s)*k,B-(y+b*s)*k)
    col(q);g.move_to(*P(0,1.4));g.line_to(*P(1,4));g.curve_to(*P(5,4.6),*P(7,7.4),*P(11,7.4));g.curve_to(*P(15,7.4),*P(17,5),*P(23,3.8));g.line_to(*P(24,1.4));g.close_path();g.fill()
    col((26,28,38));g.move_to(*P(6.5,4.7));g.curve_to(*P(8,6.6),*P(9,6.8),*P(11,6.8));g.curve_to(*P(13,6.8),*P(14.5,5.6),*P(16,4.7));g.fill()
    for d in(5,19): col((14,14,16));g.arc(*P(d,1.6),2*s*k,0,7);g.fill();col((170,170,176));g.arc(*P(d,1.6),1*s*k,0,7);g.fill()
def cor(x,y,w): R(x-.7,y,w+1.4,1.5,BR);R(x-.7,y+1.5,w+1.4,.35,WA)
def carpet(x): R(x-3,-3,6,3,(190,20,32));R(x-3,-3,.4,3,BL);R(x+2.6,-3,.4,3,BL);[ (R(x+s,0,.4,4,BL)) for s in(-4,3.6)]
def flag(x,w,h,q):
    marble(x,0,w,h);glass(x+4,0,w-8,22,6,q);cor(x,24,w);m=(w-12)/3
    for i in range(3): panel(x+3+i*(m+3),29,m,h-36)
    cor(x,h-2,w);carpet(x+w/2)
def lant(x,w,h):
    marble(x,0,w,h);glass(x+3,0,w-6,18,4);cor(x,20,w);panel(x+3,25,w-6,h-31);cor(x,h-2,w)
def salon(x,w,h):
    marble(x,0,w,h);glass(x+3,0,w-6,16,4);cor(x,18,w);n=4
    for f in range(4):
        y=23+f*(h-26)/4
        for i in range(n):
            z=x+3+i*(w-4)/n;G(z,y,(w-4)/n-2.2,(h-26)/4-4.5,(255,214,150),(236,170,100)) if random.random()<.75 else R(z,y,(w-4)/n-2.2,(h-26)/4-4.5,(58,50,56));R(z,y-.8,(w-4)/n-2.2,.8,BR)
    cor(x,h-2,w)
x=5;flag(x,60,106,(200,24,30));x+=62;lant(x,44,122);x+=46
# clock corner, own design: tapered marble tower with panels and an open bronze crown
X=x;marble(x,0,78,84);glass(x+4,0,70,22,7);cor(x,24,78);panel(x+4,29,20,48);panel(x+54,29,20,48);cor(x,82,78);cx=x+39
marble(cx-13,28,26,104);panel(cx-10,32,20,62);cor(cx-13,130,26)
for i in range(-3,4): R(cx+i*3.6-.4,132,.8,13-abs(i)*2.2,BL)
glow(cx,111,30,(255,206,130),.6);col(BR);g.arc(cx*k,B-111*k,11.4*k,0,7);g.fill();col((255,244,216));g.arc(cx*k,B-111*k,10*k,0,7);g.fill();col(DB)
for i in range(12): a=i*math.pi/6;g.set_line_width(2);g.move_to((cx+math.cos(a)*8)*k,B-(111+math.sin(a)*8)*k);g.line_to((cx+math.cos(a)*9.2)*k,B-(111+math.sin(a)*9.2)*k);g.stroke()
for a,l in((-1.0,7),(.5,5)): g.set_line_width(3.2);g.move_to(cx*k,B-111*k);g.line_to((cx+math.cos(a)*l)*k,B-(111-math.sin(a)*l)*k);g.stroke()
carpet(cx);x+=80
salon(x,50,84);x+=52;flag(x,60,112,(240,186,30));x+=62;lant(x,44,116);x+=46;salon(x,50,80);x+=52;flag(x,60,104,(30,90,200))
G(0,-3.4,W/k,3.4,(206,194,172),(176,164,146));R(0,-60,W/k,56.6,(30,31,38))
p=c.LinearGradient(0,B+9,0,B+80);p.add_color_stop_rgba(0,1,.76,.4,.28);p.add_color_stop_rgba(1,1,.76,.4,0);g.set_source(p);g.rectangle(0,B+9,W,90);g.fill()
for i in range(15):
    t=2+i*36;R(t-4,0,8,2.6,MA);R(t-4,-.4,8,.5,WA);R(t-.6,2,1.2,12,(84,60,44))
    for dx,dy,r in((-4,17,5),(4,17,5),(0,21,6.6),(0,26,4.2)): col((250,204,66) if dy!=17 else (232,176,46));g.arc((t+dx)*k,B-dy*k,r*k,0,7);g.fill()
    u=t+18;R(u-.5,0,1,20,BR);R(u-4,18.6,8,.8,BR);[R(u+s-1,19.4,2,3.6,(255,232,184)) for s in(-3.4,3.4)];glow(u,21,13,(255,204,130),.35)
for u,q in((60,(186,18,28)),(215,(236,236,238)),(395,(20,22,28))): cars(u,-20,q,1.25);glow(u+31,-17,10,(255,236,190),.6)
g.set_source_rgb(.09,.08,.09);g.rectangle(0,0,W,50);g.fill();g.set_source_rgb(1,1,1);g.select_font_face('DejaVu Sans',0,1);g.set_font_size(22);g.move_to(18,33);g.show_text('Ginmon Dori at night: marble, bronze and glowing panels (sketch)')
su.write_to_png('/tmp/b.png')

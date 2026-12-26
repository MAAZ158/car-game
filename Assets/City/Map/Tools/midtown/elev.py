import cairocffi as c,random,math
random.seed(6);W,H=1303,800;su=c.ImageSurface(c.FORMAT_RGB24,W,H);g=c.Context(su);k=1.62;B=700
def col(q,a=1): g.set_source_rgba(*[v/255 for v in q],a)
def R(x,y,w,h,q,a=1): col(q,a);g.rectangle(x*k,B-(y+h)*k,w*k,h*k);g.fill()
def G(x,y,w,h,q1,q2,hz=False):
    p=c.LinearGradient(x*k,0,(x+w)*k,0) if hz else c.LinearGradient(0,B-(y+h)*k,0,B-y*k);p.add_color_stop_rgb(0,*[v/255 for v in q1]);p.add_color_stop_rgb(1,*[v/255 for v in q2]);g.set_source(p);g.rectangle(x*k,B-(y+h)*k,w*k,h*k);g.fill()
def glow(x,y,r,q,a):
    p=c.RadialGradient(x*k,B-y*k,0,x*k,B-y*k,r*k);v=[t/255 for t in q];p.add_color_stop_rgba(0,*v,a);p.add_color_stop_rgba(1,*v,0);g.set_source(p);g.paint()
p=c.LinearGradient(0,0,0,H);p.add_color_stop_rgb(0,.02,.04,.11);p.add_color_stop_rgb(.88,.13,.17,.30);g.set_source(p);g.paint()
GL,GD,ST,LI,SV=(34,54,86),(16,24,42),(204,206,208),(150,205,255),(150,162,178)
for i in range(26):                                                # city behind
    x=i*33+random.random()*10;h=60+random.random()*110;R(x,0,26,h,(20,28,50))
    for j in range(10): R(x+3+random.random()*18,10+random.random()*(h-16),2,1.4,(170,200,235),.5)
def base(x,w,h=20):
    G(x-2,0,w+4,h,(226,228,230),(184,188,194));G(x+2,1,w-4,h-5,(255,232,196),(214,226,240))
    n=int(w//9)
    for i in range(n+1): R(x+2+i*(w-4.6)/n,1,.6,h-5,(70,78,92))
    R(x-3,h-1,w+6,1.6,SV);R(x-3,h-1.6,w+6,.6,LI)
def tower(x,w,h,fin=False,lit=.36,line=True):
    G(x,0,w,h,GL,GD);G(x,0,w*.35,h,(56,84,124),(24,36,60));f=int((h-24)//6);n=int(w//4.6)
    for j in range(f):
        y=24+j*(h-26)/f
        if random.random()<.25: R(x+1,y,w-2,3.4,(196,222,246),.85);continue
        for i in range(n):
            if random.random()<lit: R(x+1+i*(w-2)/n,y,(w-2)/n-.6,3.6,random.choice([(196,222,246),(214,232,248),(255,226,184),(150,190,232)]),.85)
    for j in range(f): R(x,24+j*(h-26)/f-.9,w,.45,(92,112,140),.8)
    if fin:
        for i in range(n+1): R(x+i*(w-.5)/n,22,.5,h-22,(150,166,188),.75)
    if line: R(x+w-.9,22,.9,h-22,LI);R(x,h-.8,w,.9,LI);glow(x+w,h,20,LI,.25)
    base(x,w)
def step(x,w,h):
    tower(x,w,h*.5);tower(x+w*.12,w*.76,h*.78);tower(x+w*.26,w*.48,h);base(x,w)
tower(6,62,168,True);tower(74,46,120);step(126,58,222)
# landmark
x=196;tower(x,80,318,True,.42);G(x+6,300,68,18,(60,88,130),GL);R(x-6,318,92,3,ST);R(x-6,317.4,92,.7,LI);col((235,240,246));g.set_line_width(2);g.move_to((x+34)*k,B-323*k);g.line_to((x+34)*k,B-331*k);g.move_to((x+46)*k,B-323*k);g.line_to((x+46)*k,B-331*k);g.move_to((x+34)*k,B-327*k);g.line_to((x+46)*k,B-327*k);g.stroke();R(x+78,321,1,26,SV);glow(x+78.5,348,10,(255,70,60),.8);R(x+38,24,4,290,LI,.9);glow(x+40,318,46,LI,.3)
# plaza sculpture in front of it
tower(286,48,104)
# twins with bridges
tower(346,52,226,False,.4);tower(462,52,226,False,.4)
for y,h in((92,13),(168,13)): R(398,y,64,h,(70,96,136));R(399,y+3,62,h-6,(255,228,186),.9);[R(398+i*8,y,.6,h,(150,166,188)) for i in range(9)];R(398,y-.7,64,.8,LI);glow(430,y,22,LI,.22)
G(394,0,72,1.4,(60,66,78),(60,66,78))
# gate tower
x=528;tower(x,104,142,True,.4);R(x+34,0,36,40,(24,30,48));G(x+37,0,30,37,(70,92,130),(40,46,58));R(x+34,40,36,1.4,LI);R(x+33,0,1.4,41,LI);R(x+69.6,0,1.4,41,LI);glow(x+52,30,26,LI,.35)
tower(642,56,182);tower(704,60,130,True);tower(770,50,196)
# street
G(0,-4,W/k,4,(190,196,204),(150,156,166));R(0,-70,W/k,66,(30,34,44));p=c.LinearGradient(0,B+8,0,B+92);p.add_color_stop_rgba(0,.6,.8,1,.22);p.add_color_stop_rgba(1,.6,.8,1,0);g.set_source(p);g.rectangle(0,B+7,W,100);g.fill()
for i in range(20):
    t=8+i*42
    if 556<t<604 or 396<t<464: continue
    R(t-5,0,10,2,ST);R(t-5,-.3,10,.5,LI);R(t-.5,2,1,8,(74,60,50));col((62,104,78));g.arc(t*k,B-14*k,6*k,0,7);g.fill();col((78,126,92));g.arc((t+3)*k,B-17*k,4*k,0,7);g.fill()
    u=t+21;R(u-.4,0,.8,20,SV);R(u-.4,19.4,7,.7,SV);R(u+3,18.8,3.6,.7,(226,238,250));glow(u+5,18,11,(200,224,250),.3)
def cars(u,y,q,s=1.1):
    def P(a,b): return ((u+a*s)*k,B-(y+b*s)*k)
    col(q);g.move_to(*P(0,1.4));g.line_to(*P(1,4));g.curve_to(*P(5,4.6),*P(7,7.4),*P(11,7.4));g.curve_to(*P(15,7.4),*P(17,5),*P(23,3.8));g.line_to(*P(24,1.4));g.close_path();g.fill();col((20,24,34));g.move_to(*P(6.5,4.7));g.curve_to(*P(8,6.6),*P(9,6.8),*P(11,6.8));g.curve_to(*P(13,6.8),*P(14.5,5.6),*P(16,4.7));g.fill()
    for d in(5,19): col((12,12,15));g.arc(*P(d,1.6),2*s*k,0,7);g.fill()
for u,q in((60,(220,224,230)),(220,(26,28,36)),(300,(196,30,36)),(566,(240,200,40)),(690,(40,110,210))): cars(u,-26,q);glow(u+28,-22,11,(225,238,255),.6);glow(u-1,-22,7,(255,50,40),.5)
g.set_source_rgb(.07,.08,.1);g.rectangle(0,0,W,50);g.fill();g.set_source_rgb(1,1,1);g.select_font_face('DejaVu Sans',0,1);g.set_font_size(22);g.move_to(18,33);g.show_text('Midtown at night: dark glass, pale stone, soft silver-blue light (sketch)')
su.write_to_png('/tmp/b.png')

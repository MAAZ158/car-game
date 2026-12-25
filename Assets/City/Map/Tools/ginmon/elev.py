import cairocffi as c,random,math
random.seed(3);W,H=1303,520;su=c.ImageSurface(c.FORMAT_RGB24,W,H);g=c.Context(su);k=2.05;B=440
def col(q,a=1): g.set_source_rgba(*[v/255 for v in q],a)
def R(x,y,w,h,q,a=1): col(q,a);g.rectangle(x*k,B-(y+h)*k,w*k,h*k);g.fill()
p=c.LinearGradient(0,0,0,H);p.add_color_stop_rgb(0,.05,.06,.14);p.add_color_stop_rgb(.8,.2,.15,.2);g.set_source(p);g.paint()
CR,ST,BR,WA,DK=(214,200,172),(186,172,148),(140,96,52),(255,196,120),(40,38,44)
def glow(x,y,r,q,a): 
    p=c.RadialGradient(x*k,B-y*k,0,x*k,B-y*k,r*k);v=[t/255 for t in q];p.add_color_stop_rgba(0,*v,a);p.add_color_stop_rgba(1,*v,0);g.set_source(p);g.paint()
def stone(x,w,h,fl,base=CR):
    R(x,0,w,h,base);R(x,h-3,w,3,BR);R(x-.6,28,w+1.2,1.6,BR)
    R(x+3,1,w-6,24,WA);[R(x+3+i*(w-6)/4-.4,1,.8,24,BR) for i in range(5)]
    n=int((w-6)//9)
    for f in range(fl):
        y=33+f*(h-40)/fl
        for i in range(n):
            q=x+4+i*(w-8)/n;lit=random.random()<.6;R(q,y,(w-8)/n-3,(h-40)/fl-5,(255,205,140) if lit else (70,66,72));R(q,y-1.2,(w-8)/n-3,1,BR)
def lantern(x,w,h):
    n=int(w//4);m=int((h-26)//5);R(x,0,w,h,BR)
    for i in range(n):
        for j in range(m): t=random.random();R(x+.6+i*(w-1)/n,26+j*(h-28)/m,(w-1)/n-.5,(h-28)/m-.5,(255,int(170+50*t),int(80+70*t)))
    R(x+2,1,w-4,22,(255,215,160))
def slim(x,w,h,s):
    R(x,0,w,h,(96,62,54));R(x+2,1,w-9,16,(255,190,110))
    for j in range(5): R(x+2,22+j*11.5,w-10,7,(255,200,130) if random.random()<.7 else DK)
    R(x+w-6,20,5,h-28,s)
def bout(x,w,h):
    R(x,0,w,h,(196,146,112));R(x+2,1,w-4,19,WA);R(x,21,w,2,BR)
    for j in range(3):
        for i in range(3): R(x+3+i*(w-4)/3,27+j*12,(w-4)/3-3,8,(255,205,140) if random.random()<.6 else (70,60,62))
x=6
stone(x,60,110,7);x+=62;lantern(x,44,125);x+=46;bout(x,34,66);x+=36;stone(x,60,104,6,ST);x+=62
# clock corner: round stone tower with bronze dome
cx=x+40;R(x,0,80,92,CR);R(x-1,28,82,1.6,BR);R(x-1,90,82,2.4,BR);R(x+3,1,74,24,WA);[R(x+3+i*9.2,1,.9,24,BR) for i in range(9)]
for j in range(4):
    for i in range(8): R(x+4+i*9.2,34+j*13.5,6.4,9.5,(255,205,140) if random.random()<.65 else (70,66,72))
R(cx-14,92,28,20,CR);R(cx-15,111,30,2,BR);col(BR);g.arc(cx*k,B-113*k,14*k,math.pi,0);g.fill();R(cx-.6,126,1.2,12,BR)
glow(cx,102,26,(255,210,130),.55);col((255,240,205));g.arc(cx*k,B-102*k,8*k,0,7);g.fill();col(DK);g.set_line_width(2.4)
for a,l in((-1.2,6),(.5,4.4)): g.move_to(cx*k,B-102*k);g.line_to((cx+math.cos(a)*l)*k,B-(102-math.sin(a)*l)*k);g.stroke()
x+=82
for s,h in(((255,120,90),84),((255,190,70),78),((110,200,220),84)): slim(x,24,h,s);x+=25.5
bout(x,34,66);x+=36;lantern(x,44,118);x+=46;stone(x,60,112,7);x+=62;slim(x,24,84,(230,90,130));x+=26;bout(x,34,66)
R(0,-3,W/k,3,(150,143,132));R(0,-40,W/k,37,(44,46,54));R(0,-8,W/k,.6,(255,190,120),.35)
for i in range(19):                                   # golden trees and bronze lamps
    t=14+i*34;R(t-.7,0,1.4,12,(84,60,44))
    for dx,dy,r in((0,20,8.5),(-5,16,6),(5,16,6),(0,27,5.5)): col((246,196,58) if dy!=16 else (226,168,40));g.arc((t+dx)*k,B-dy*k,r*k,0,7);g.fill()
    u=t+17;R(u-.45,0,.9,19,BR);[R(u+s-1.1,18.5,2.2,4,(255,226,170)) for s in(-3.4,3.4)];R(u-3.6,18,7.2,.7,BR);glow(u,20,15,(255,200,120),.33)
for u,q in((92,(200,30,40)),(330,(240,240,240)),(520,(30,110,220))):
    R(u,-24,24,5,q);col(q);g.move_to((u+4)*k,B+19*k);g.line_to((u+8)*k,B+14.5*k);g.line_to((u+15)*k,B+14.5*k);g.line_to((u+20)*k,B+19*k);g.fill();[(col((15,15,18)),g.arc((u+d)*k,B+24*k,2.3*k,0,7),g.fill()) for d in(5,19)];glow(u+27,-22,10,(255,230,180),.5)
g.set_source_rgb(.09,.08,.09);g.rectangle(0,0,W,50);g.fill();g.set_source_rgb(1,1,1);g.select_font_face('DejaVu Sans',0,1);g.set_font_size(22);g.move_to(18,33);g.show_text('The mood on Ginmon Dori at night (simple sketch)')
su.write_to_png('/tmp/b.png')

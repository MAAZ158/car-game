# the built ground, drawn from the test run
import re
s=open('/home/claude/kita/v3d.py').read();a=s.index("exn=EX.buffer(13)");b=s.index("def strip(")
s2=s[:a]+'''rows=[l.rstrip('\\n').split('\\t') for l in open('/home/claude/rb/t/kk.txt')]
G=np.array([list(map(float,r_[1].split(','))) for r_ in rows if r_[0]=='G']);exn=EX.buffer(13);S_=prep(EX);W_=prep(exn)
def quad(a,b,c_,d,col,e=0,lit=None): tri(a,b,c_,col,e,lit);tri(a,c_,d,col,e,lit)
V=lambda x,y,z:np.array([x,y,z],float)
for j in range(284):
    for i in range(304):
        x,z=-2160+i*4+2,-1080+j*4+2;p=Point(x+2,z+2);sl=max(G[j:j+2,i:i+2].flat)-min(G[j:j+2,i:i+2].flat);col=(58,60,68) if S_.contains(p) else (150,146,140) if W_.contains(p) else (112,106,98) if sl>4.2 else (92,122,70) if (x//24+z//24)%2 else (97,128,74);o=.4 if S_.contains(p) else 0
        quad(V(x,G[j,i]+o,z),V(x+4,G[j,i+1]+o,z),V(x+4,G[j+1,i+1]+o,z+4),V(x,G[j+1,i]+o,z+4),col)
for r_ in rows:
    if r_[0]=='P':
        c4=np.array(r_[3:15],float).reshape(4,3);s_=np.array(r_[15:18],float);col=tuple(map(float,r_[18:21]));e=1 if 'Lamp' in r_[2] else 0
        if r_[2]=='PostLight' : continue
        Cc=[c4[0]+c4[1]*s_[0]/2*i+c4[2]*s_[1]/2*j_+c4[3]*s_[2]/2*k_ for i in(-1,1) for j_ in(-1,1) for k_ in(-1,1)]
        for q in((0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5)): quad(*[Cc[t] for t in q],col,e)
    if r_[0]=='B':
        x,y,z=map(float,r_[2:5]);tall={'Kita_LanternPost':8.5,'Kiri_Lamp_DoubleArm':16}.get(r_[1])
        def bx(c_,w,h,d,col,e=0):
            Cc=[c_+V(w/2*i,h*j_,d/2*k_) for i in(-1,1) for j_ in(0,1) for k_ in(-1,1)]
            for q in((0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5)): quad(*[Cc[t] for t in q],col,e)
        if tall: bx(V(x,y,z),.8,tall,.8,(80,54,44));bx(V(x,y+tall-1,z),2,2.4,2,(255,180,90),1)
        elif 'Gate' in r_[1]:
            for i in(-1,1): bx(V(x,y,z+18*i),6,30,8,(150,78,60))
            bx(V(x,y+19,z),6,11,28,(150,78,60))
'''+s[s.index("P=[np.array(p)-cam for p in Pn]"):]
exec(s2)

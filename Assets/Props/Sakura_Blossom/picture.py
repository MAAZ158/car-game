# Sakura_Blossom: twigs full of cherry blossom, four different ones in one picture (upper row light, lower row the shaded inside of the crown).
# Every blossom is drawn: five notched petals, tilted, with its own shade; far ones first and darker, near ones last and lighter. Ragged outline, holes, single blossoms, buds.
import numpy as np,cv2,os
from scipy.ndimage import gaussian_filter
OUT=os.path.dirname(os.path.abspath(__file__))+'/Export/';C=512;SS=2;S=C*SS
def cell(seed):
    r=np.random.RandomState(seed);col=np.zeros((S,S,3),np.float32);al=np.zeros((S,S),np.float32);hgt=np.zeros((S,S),np.float32)
    # twig: one stem from the bottom, forks; blossom sits round the forks and ends
    segs=[];puffs=[]
    def grow(p,a,L,w,o):
        q=p.copy();n=5
        for i in range(n):
            if o<3 and i==3: puffs.append((q,r.uniform(.055,.085)*S,r.rand()*.8))
            a+=r.normal(0,.13);t=q+np.array([np.sin(a),-np.cos(a)])*L/n;segs.append((q,t,w*(1-i*.1)));q=t
        if o>0: puffs.append((q,r.uniform(.080,.125)*S*(1.0 if o<3 else .8),r.rand()))
        if o<3:
            for s in(-1,1)[::1 if r.rand()<.5 else -1]: grow(q,a+s*r.uniform(.45,.85),L*r.uniform(.68,.85),w*.65,o+1)
            if o<2 and r.rand()<.8: grow(q,a+r.normal(0,.12),L*.8,w*.7,o+1)
    grow(np.array([S*.5,S*.99]),r.normal(0,.06),S*.28,6.5*SS,0)
    P=np.array([p for p,_,_ in puffs]);lo,hi=P.min(0),P.max(0);m=S*.125;f=np.array([(S-2*m)/(hi[0]-lo[0]),(S*.70)/(hi[1]-lo[1])]);T=lambda p:np.array([m+(p[0]-lo[0])*f[0],m+(p[1]-lo[1])*f[1]])
    stem=T(np.array([S*.5,S*.99]))
    for a,b,w in segs:
        a,b=T(a),T(b);cv2.line(col,tuple(a.astype(int).tolist()),tuple(b.astype(int).tolist()),(74,84,112),max(2,int(w*.6)),cv2.LINE_AA);cv2.line(al,tuple(a.astype(int).tolist()),tuple(b.astype(int).tolist()),1.,max(2,int(w*.6)),cv2.LINE_AA)
    fl=[]
    for p,R,z in puffs:
        c=T(p);n=int(30*(R/(.1*S))**2)
        for _ in range(n):
            d=r.randn(3);d/=np.linalg.norm(d);k=r.rand()**.4;q=c+d[:2]*R*k*np.array([1.12,.95]);fl.append((z*.9+d[2]*k*.8+r.normal(0,.1),q,d*k))
        for _ in range(3): an=r.uniform(0,6.28);fl.append((r.rand(),c+np.array([np.cos(an),np.sin(an)])*R*r.uniform(1.1,1.5),np.array([np.cos(an),np.sin(an),.2])))
    fl.sort(key=lambda q:q[0]);zs=np.array([q[0] for q in fl]);z0,z1=zs.min(),zs.max()
    for z,q,d in fl:
        if not(18*SS<q[0]<S-18*SS and 16*SS<q[1]<S-16*SS): continue
        t=(z-z0)/(z1-z0);Rf=r.uniform(12.5,16.5)*SS;sq=r.uniform(.55,1);rot=r.uniform(0,6.28);tl=r.uniform(0,6.28);sh=.70+.32*t+.07*(-d[1])+r.normal(0,.025)
        def pt(x,y): # tilted disc
            u,v=x*np.cos(rot)-y*np.sin(rot),x*np.sin(rot)+y*np.cos(rot);v*=sq;return [int((q[0]+u*np.cos(tl)-v*np.sin(tl))*8),int((q[1]+u*np.sin(tl)+v*np.cos(tl))*8)]
        for k in range(5):
            b=k*2*np.pi/5+r.normal(0,.05);L=Rf*r.uniform(.92,1.05);out=[]
            for s,w in((0,.0),(.35,.27),(.7,.40),(.93,.27),(1,.13),(.90,.0),(1,-.13),(.93,-.27),(.7,-.40),(.35,-.27)): out.append(pt(L*(s*np.cos(b)-w*np.sin(b)),L*(s*np.sin(b)+w*np.cos(b))))
            o=np.array(out,np.int32);g=sh*r.uniform(.95,1.03);pink=np.array([.93-.07*(1-t),.885-.12*(1-t),.985])*255*g
            cv2.fillPoly(col,[o],pink.tolist(),cv2.LINE_AA,3);cv2.fillPoly(al,[o],1.,cv2.LINE_AA,3);cv2.fillPoly(hgt,[o],float(z),cv2.LINE_AA,3)
            i=np.array([pt(L*(s*np.cos(b)-w*np.sin(b)),L*(s*np.sin(b)+w*np.cos(b))) for s,w in((0,0),(.34,.12),(.50,0),(.34,-.12))],np.int32);cv2.fillPoly(col,[i],(pink*np.array([.90,.80,.99])).tolist(),cv2.LINE_AA,3)
        c=pt(0,0);cv2.circle(col,c,int(Rf*.16*8),(np.array([160,130,226])*g).tolist(),-1,cv2.LINE_AA,3)
    d=lambda x:cv2.resize(x,(C,C),interpolation=cv2.INTER_AREA);return d(col),np.clip(d(al),0,1),d(hgt)
cells=[cell(s) for s in(11,15)]
def fillout(c,a): # colour runs on under the see-through part, so that no dark rim appears from afar
    w=a[...,None];k,b=c*w,w.copy();o=c.copy();m=a>.5;base=(c*w).sum((0,1))/w.sum();res=np.where(m[...,None],c,0)
    for s in(2,6,18,60): g=gaussian_filter(k,(s,s,0));h=gaussian_filter(b,(s,s,0));res=np.where((res.sum(2)==0)[...,None]&(h>.02),g/np.maximum(h,1e-4),res)
    return np.where((res.sum(2)==0)[...,None],base,res)
light=np.hstack([fillout(c,a) for c,a,h in cells]);A=np.hstack([a for c,a,h in cells]);Hh=np.hstack([h for c,a,h in cells])
dark=light*np.array([.90,.86,.945]);soft=np.vstack([light,dark]);A2=np.vstack([A,A]);H2=np.vstack([Hh,Hh])
g=soft.mean(2,keepdims=True);pale=np.clip((soft*.40+g*.60)*np.array([1.10,1.10,1.13])+8,0,255)
sv=lambda n,c:cv2.imwrite(OUT+n,np.dstack([c,A2*255]).clip(0,255).astype(np.uint8));sv('Sakura_Blossom_Soft.png',soft);sv('Sakura_Blossom_Pale.png',pale)
h=gaussian_filter(H2*A2,1.2)*3+soft.mean(2)/255*2;gy,gx=np.gradient(h);n=np.dstack([gx*1.0,-gy*1.0,np.ones_like(h)]);n/=np.linalg.norm(n,axis=2,keepdims=True)  # BGR: blue z, green y, red x
nm=np.dstack([n[...,2],-n[...,1]*1,-n[...,0]]);cv2.imwrite(OUT+'Sakura_Blossom_Normal.png',((nm*.5+.5)*255).clip(0,255).astype(np.uint8));cv2.imwrite(OUT+'Sakura_Blossom_Rough.png',np.full((1024,1024),215,np.uint8))
bg=np.array([190,140,95]);v=soft*A2[...,None]+bg*(1-A2[...,None]);w=pale*A2[...,None]+bg*(1-A2[...,None]);cv2.imwrite('/tmp/bl.jpg',np.hstack([v,w])[:,:]);print('cover',A.mean())

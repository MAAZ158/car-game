# the finished district, drawn from the test run: ground of v3b plus buildings and trees
s=open('/home/claude/kita/v3b.py').read();i=s.index("'''+s[s.index(\"P=[np")
extra='''
    if r_[0]=='B':
        n_=r_[1];x,y,z,dx,dz=map(float,r_[2:7]);HTS=dict(House=26,House_V1=26,House_V2=26,House_B=26,HillHouse=34,Bar_V1=22,Bar_V2=22,Inn=83,Salon=22,Arcade=41,BathHouse=34,MusicHall=36,TeaHouse=18,FireTower=93);KH=dict(Shop=25,RowHouse=24,CornerStore=22,ModernHouse=29,OldHouse=20,Apartment=33,Storehouse=22,TempleHall=39)
        base_=n_.replace('Kita_','').replace('Kiri_','').replace('_Honey','').replace('_Cream','')
        if base_ in HTS or base_ in KH:
            h=HTS.get(base_) or KH[base_];key={'House_V1':'House','House_V2':'House','Bar_V1':'Bar','Bar_V2':'Bar'}.get(base_,base_);w_,d_=SZ_[key];Z=V(-dx,0,-dz);X=np.cross(V(0,1,0),Z);o=V(x,y,z);col=(120,84,58) if 'Honey' in n_ else (188,176,152) if 'Cream' in n_ else dict(House=(84,62,50),House_B=(84,62,50),HillHouse=(150,136,116),Bar=(96,56,44),Inn=(124,56,42),Salon=(168,132,118),Arcade=(92,66,56),BathHouse=(176,164,146),MusicHall=(112,66,56),TeaHouse=(150,128,100),FireTower=(160,48,38),ModernHouse=(170,168,162),Apartment=(164,152,136),Storehouse=(196,190,178),TempleHall=(112,66,50)).get(key,(120,98,80));rng=random.Random(int(x*7+z))
            def bb(b,w,hh,d,c,e=0):
                C8=[b+X*w/2*i+V(0,hh*j_,0)+Z*d/2*k_ for i in(-1,1) for j_ in(0,1) for k_ in(-1,1)]
                for q in((0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5)): quad(*[C8[t] for t in q],c,e)
            def rf(b,w,d,hh,c=(58,68,82)):
                a=[b+X*w/2*i+Z*d/2*j for i,j in((-1,-1),(1,-1),(1,1),(-1,1))];m1,m2=b-X*w*.36+V(0,hh,0),b+X*w*.36+V(0,hh,0);quad(a[0],a[1],m2,m1,c);quad(a[3],a[2],m2,m1,c);tri(a[0],a[3],m1,c);tri(a[1],a[2],m2,c)
            def wn(b,w,d,hh,p,c):
                for A_,B_,a_,b_ in((X,Z,w,d),(Z,X,d,w)):
                    n=max(1,int(a_/8))
                    for i in range(n):
                        for s_ in(-1,1):
                            if rng.random()<p: q0=b+A_*((i+.5)/n-.5)*a_+B_*s_*(b_/2+.2)+V(0,3,0);quad(q0-A_*2.4,q0+A_*2.4,q0+A_*2.4+V(0,hh,0),q0-A_*2.4+V(0,hh,0),c,1)
            def lan(p,s_=2,c=(255,120,60)): bb(p,s_,s_*1.2,s_,c,1)
            if key=='FireTower':
                for i in(-1,1):
                    for j_ in(-1,1): bb(o+X*10*i+Z*10*j_,1.8,72,1.8,col)
                for q in range(1,6): bb(o+V(0,q*12,0),22,1,22,(110,40,34))
                bb(o+V(0,70,0),26,1.5,26,col);bb(o+V(0,71,0),16,10,16,(255,190,110),1);rf(o+V(0,82,0),25,25,10)
            elif key=='Inn':
                for f_ in range(5):
                    ww,dd=w_-8-f_*6,d_-8-f_*5;b=o+V(0,f_*14,0);bb(b,ww,14,dd,col);wn(b,ww,dd,7,.96,(255,190,100));bb(b+V(0,13,0),ww+8,1.4,dd+8,(58,68,82))
                    for i in range(-3,4):
                        for s_ in(-1,1): lan(b+X*i*ww/7+Z*s_*(dd/2+3)+V(0,10,0));lan(b+X*s_*(ww/2+3)+Z*i*dd/7+V(0,10,0))
                rf(o+V(0,70,0),w_-22,d_-18,13)
            else:
                ww,dd=w_-3,d_-3;e_=h*.72;bb(o,ww,e_,dd,col);n=max(1,int(e_/10))
                for f_ in range(n): wn(o+V(0,f_*10,0),ww,dd,5,.5 if key in('House','House_B','HillHouse','OldHouse','ModernHouse','Apartment','Storehouse','RowHouse') else .85,(255,196,112) if key!='Arcade' else rng.choice([(255,70,180),(70,220,255)]))
                if key in('Apartment','ModernHouse'): bb(o+V(0,e_,0),w_,1.5,d_,(120,116,112))
                else: rf(o+V(0,e_,0),w_+1,d_+1,h*.28)
                if key=='Arcade':
                    for s_ in(-1,1): bb(o+V(0,13,0)+Z*s_*(dd/2+.8),ww,1,.8,(255,60,180),1);bb(o+V(0,24,0)+Z*s_*(dd/2+.8),ww,1,.8,(60,220,255),1)
                    bb(o+V(0,38,0),1.6,8,1.6,(40,40,44));lan(o+V(0,45,0),6,(255,40,36))
                if key=='BathHouse': bb(o-X*20+Z*20,5,75,5,(150,96,78))
                if key in('Bar',): lan(o-Z*(dd/2+1.2)+X*4+V(0,8,0),2.4,(255,70,40))
        TT={'Maple_Tree':(186,74,44),'Pine_Tree':(46,82,54),'Zelkova_Tree_V3':(82,122,60),'Sakura_Tree_B':(226,144,176)}
        if n_ in TT:
            g_=glow(x,z);s_=.68;R=11*s_;ring=[(math.cos(a),math.sin(a)) for a in np.linspace(0,6.283,8)]
            for h0,h1,q in((0,12,1),(9,16,R*.75),(14,24,R),(22,31,R*.62)):
                for a,b in zip(ring,ring[1:]):
                    A=V(x+a[0]*q,y+h0*s_,z+a[1]*q);B=V(x+b[0]*q,y+h0*s_,z+b[1]*q);U=V(0,(h1-h0)*s_,0);cc=(86,66,52) if q==1 else tuple(v*(.8+.06*(h0>12)+.12*(h0>20)) for v in TT[n_]);quad(A,B,B+U,A+U,cc,0,g_*.8);tri(A+U,B+U,V(x,y+(h1+2)*s_,z),cc,0,g_*.8)
'''
s=s[:i]+"'''+EX_+s[s.index(\"P=[np"+s[i+len("'''+s[s.index(\"P=[np"):]
s=s.replace("if r_[2]=='PostLight' : continue","if r_[2] in('PostLight','RoomLight','RoomsFar') : continue").replace("e=1 if 'Lamp' in r_[2] else 0","e=1 if 'Lamp' in r_[2] or 'Lantern' in r_[2] else 0")
import re
src=open('/home/claude/kita/houses.py').read();SZ_=eval(re.search(r"^SZ=(dict\(.*\))$",src,re.M).group(1))
EX_=extra
exec(s)

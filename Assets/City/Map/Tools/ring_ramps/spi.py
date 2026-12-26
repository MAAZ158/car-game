from ramp0 import *
import sys
cx,cz=C;TOP=75.0;RM=225.;W=26
M=json.load(open(D+'markers.json'))['scramble_ring']
hm=cv2.imread(D+'heightmap_16bit.png',-1)
def gy(x,z): return hm[int(round((z+4750)/4)),int(round((x+4750)/4))]/65535*1000-40
near=[(r,l) for r,l in rd if l.distance(Point(*C))<520 and r['id']!='scr_ring']
G=[(r,l,l.buffer(r['width']/2,cap_style='flat')) for r,l in near if r['mode']=='ground']
E=[(r['id'],l.buffer(r['width']/2+2)) for r,l in near if r['mode']!='ground']
GU=unary_union([g[2] for g in G])
rail=json.load(open(D+'shinbaya_rail.json'));tr=[]
def walk(o,k=''):
    if isinstance(o,dict):
        for a,b in o.items(): walk(b,k+'/'+a)
    elif isinstance(o,list) and o and isinstance(o[0],list) and len(o)>3 and all(isinstance(q,list) and len(q)==3 and isinstance(q[0],(int,float)) for q in o): tr.append((k,LineString([(q[0],q[2]) for q in o])))
walk(rail);RL=[l.buffer(20) for k,l in tr if l.distance(Point(*C))<520]
P=M['pillar_spots']
def helix(th,kind,R,ang,e):
    u=np.array([math.cos(math.radians(th)),math.sin(math.radians(th))]);H=np.array(C)+u*(RM+R)
    s=1 if kind=='on' else -1   # going down from the top: on-ramp backwards (angle grows), off forwards (angle falls)
    a=np.radians(th+180+s*np.arange(0,ang+.1,3));pts=np.c_[H[0]+R*np.cos(a),H[1]+R*np.sin(a)]
    f=a[-1];d=s*np.array([-math.sin(f),math.cos(f)])
    n=max(2,int(e/3));t=[pts[-1]+d*e*(i+1)/n for i in range(n)]
    return H,np.vstack([pts,t]),d,len(pts)
def prof(L,flat,y0): # height below top along the way down
    run=L-flat-6
    def h(s):
        t=min(max((s-flat)/run,0),1);e=.1;f=(t*t/(2*e) if t<e else (t-e/2) if t<1-e else (1-e)-(1-t)**2/(2*e))/(1-e);return TOP+(y0-TOP)*f
    return h
if __name__=='__main__':
    print([k for k,_ in tr][:9],len(RL),len(P),[g[0]['id'] for g in G]);out=[]
    for R in(34,38):
      for kind in('on','off'):
        for th in range(0,360,4):
            H=np.array(C)+np.array([math.cos(math.radians(th)),math.sin(math.radians(th))])*(RM+R);disk=Point(*H).buffer(R+W/2+3)
            if any(b.intersects(disk) for _,b in E) or any(b.intersects(disk) for b in RL): continue
            hd=[b[0] for b in B if b[1].intersects(disk)]
            if len(hd)>4: continue
            flat=math.radians(78)*R
            for ang in range(600,1100,12):
                La=math.radians(ang)*R
                for e in(8,20,32,44):
                    L=La+e
                    if (TOP-15)/(L-flat-6)/.9>.165 or L>620: continue
                    H,p,d,n=helix(th,kind,R,ang,e);end=p[-1];pe=Point(*end)
                    g=[q for q in G if q[2].contains(pe)]
                    if not g: continue
                    con=LineString(p[n-1:]).buffer(W/2+3,cap_style='flat')
                    if any(b.intersects(con) for _,b in E) or any(b.intersects(con) for b in RL): continue
                    y0=gy(*end);h=prof(L,flat,y0);cum=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]
                    lowl=0
                    for i in range(len(p)):
                        hh=h(cum[i]);
                        if hh-3.5-15<15 and cum[i]<L-W*0.8:
                            lowl+=GU.intersection(LineString([p[i]-0.01,p[i]+.01]).buffer(W/2)).area/(math.pi*169)*(3 if i else 3)
                    hit=hd+[b[0] for b in B if b[1].intersects(con) and b[0] not in hd]
                    out.append((len(hit)*30+lowl+abs(L-500)/20,kind,th,R,ang,e,round((TOP-y0)/(L-flat-6)/.9*100,1),round(lowl),[(b[0],round(b[1]),round(b[3])) for b in hit],g[0][0]['id']))
    out.sort(key=lambda o:o[0])
    for k in('on','off'):
        seen={}
        for o in out:
            if o[1]==k and seen.setdefault(o[2]//12,0)<1: seen[o[2]//12]+=1;print(o)

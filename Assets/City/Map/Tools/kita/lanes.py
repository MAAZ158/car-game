from kbase import *
L=[]
def lane(n,w,P,k='car'): L.append((n,w,spl(P),k))
# E: the hill
lane('hill_up',26,[(-1478,-176),(-1425,-158),(-1350,-138),(-1262,-134),(-1178,-160),(-1138,-225),(-1140,-300),(-1165,-372),(-1222,-402),(-1262,-372)])
lane('hill_down',26,[(-1318,-362),(-1352,-404),(-1356,-458),(-1328,-508),(-1360,-548),(-1420,-540),(-1486,-528)])
lane('hill_east',22,[(-1146,-212),(-1100,-190),(-1050,-186)])
lane('hill_north',20,[(-1326,-512),(-1270,-540),(-1196,-548),(-1130,-556),(-1050,-560)])
lane('stairs_grand',16,[(-1484,-300),(-1440,-300),(-1390,-303),(-1346,-306)],'stairs')
lane('stairs_south',10,[(-1373,-70),(-1372,-108),(-1362,-150),(-1340,-205),(-1318,-252)],'stairs')
lane('stairs_salon',9,[(-1430,-160),(-1432,-200),(-1424,-250),(-1424,-300)],'stairs')
lane('stairs_east',9,[(-1050,-330),(-1100,-330),(-1160,-326),(-1212,-322)],'stairs')
lane('stairs_back',9,[(-1246,-546),(-1240,-490),(-1236,-440),(-1246,-396)],'stairs')
# C: temple block (real lanes)
lane('temple_n',22,[(-1512,-535),(-1617,-522),(-1670,-514),(-1713,-508),(-1760,-528),(-1800,-560),(-1830,-608)])
lane('temple_s',22,[(-1617,-519),(-1612,-458),(-1614,-400),(-1622,-345)])
lane('temple_w',22,[(-1772,-530),(-1835,-458),(-1895,-385),(-1925,-345)])
# D: garden block (real lanes)
lane('garden_1',22,[(-1503,-214),(-1560,-210),(-1604,-208),(-1650,-262),(-1699,-318),(-1716,-345)])
lane('garden_2',22,[(-1677,-50),(-1700,-72),(-1724,-110),(-1762,-152),(-1858,-224),(-1948,-284),(-1990,-345)])
lane('garden_3',9,[(-1602,-208),(-1600,-146),(-1660,-131),(-1724,-112)],'stairs')
# A: north west (real lanes)
lane('nw_1',24,[(-1534,-838),(-1600,-846),(-1666,-838),(-1740,-812),(-1800,-770),(-1850,-712),(-1892,-630)])
lane('nw_2',22,[(-1622,-1010),(-1640,-960),(-1648,-900),(-1654,-842)])
lane('nw_3',22,[(-1649,-897),(-1720,-926),(-1800,-960),(-1880,-930),(-1960,-860),(-2010,-830)])
# B: north east (real lanes)
lane('ne_1',22,[(-1510,-846),(-1459,-851),(-1392,-874),(-1345,-908),(-1326,-985)])
lane('ne_2',22,[(-1392,-876),(-1382,-800),(-1300,-762),(-1210,-758),(-1130,-800),(-1050,-812)])
lane('yokocho',11,[(-1444,-628),(-1436,-690),(-1446,-750),(-1434,-806),(-1440,-852)],'alley')
P0=spl([(-1484,-436),(-1385,-438),(-1280,-442),(-1180,-445),(-1062,-446)]);TUN=LineString(P0)
CAR=unary_union([LineString(p).buffer(w/2,cap_style=2) for n,w,p,k in L if k=='car']);FOOT=unary_union([LineString(p).buffer(w/2,cap_style=2) for n,w,p,k in L if k!='car'])
# heights of the car lanes: steady climbs; the ground follows them
import kbase
RD={}
def sl(p): return np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]
LP={n:LineString(p) for n,w,p,k in L}
TOP=H(-1290,-325)
def prof(n,ctrl=None):
    w,p=next((w,p) for a,w,p,k in L if a==n);s=sl(p);S=s[-1]
    if ctrl is None:
        y=np.array([H(*q) for q in p]);y0,y1=y[0],y[-1]
        for _ in range(400): y[1:-1]=.5*y[1:-1]+.25*(y[:-2]+y[2:])
        y[0],y[-1]=y0,y1
    else: y=np.interp(s/S,[c[0] for c in ctrl],[c[1] for c in ctrl]);y=gaussian_filter(y,2,mode='nearest')
    for e in(0,-1): # an end at a street that exists starts at that street's height
        if EX.distance(Point(p[e]))<26:
            r=range(len(p)) if e==0 else range(len(p)-1,-1,-1);k=next((q for q in r if EX.distance(Point(p[q]))>1.5),e) if EX.distance(Point(p[e]))<1.5 else e
            i_=min(ex,key=lambda q:ex[q].distance(Point(p[k])));A_=gl[i_]['points'];l_=line[i_];ry=np.interp(l_.project(Point(p[k])),np.r_[0,np.cumsum([math.hypot(b[0]-a[0],b[-1]-a[-1]) for a,b in zip(A_,A_[1:])])],[a[1] for a in A_])
            y=y+(ry-y[k])*np.clip(1-np.abs(s-s[k])/80,0,1)
    RD[n]=(w,p,s,y);return y
def on(n,x,z):
    w,p,s,y=RD[n];return float(np.interp(LP[n].project(Point(x,z)),s,y))
h=lambda n,i:H(*next(p for a,w,p,k in L if a==n)[i])
prof('hill_up',[(0,h('hill_up',0)),(.56,38.5),(1,TOP-1)]);prof('hill_down',[(0,TOP-1),(1,h('hill_down',-1))])
prof('hill_east',[(0,on('hill_up',-1146,-212)),(1,h('hill_east',-1))]);prof('hill_north',[(0,on('hill_down',-1326,-512)),(1,h('hill_north',-1))])
prof('temple_n');prof('temple_s',[(0,on('temple_n',-1617,-519)),(1,h('temple_s',-1))]);prof('temple_w',[(0,on('temple_n',-1772,-530)),(1,h('temple_w',-1))])
for n in('garden_1','garden_2','nw_1','nw_2','nw_3','ne_1'): prof(n)
prof('ne_2',[(0,on('ne_1',-1392,-876)),(1,h('ne_2',-1))])
xs=X0+C*np.arange(NX);zs=Z0+C*np.arange(NZ);fix=mask(EX.buffer(6));off=np.zeros(HH.shape);W_=0
off=np.where(fix,T+.5-HH,0)
for n,(w,p,s,y) in RD.items():
    l=LP[n];pg=prep(l.buffer(w/2+5));x0,z0,x1,z1=l.buffer(w).bounds
    for b in range(max(0,int((z0-Z0)//C)),min(NZ,int((z1-Z0)//C)+2)):
        for a in range(max(0,int((x0-X0)//C)),min(NX,int((x1-X0)//C)+2)):
            q=Point(xs[a],zs[b])
            if pg.contains(q) and not fix[b,a] : off[b,a]=np.interp(l.project(q),s,y)-HH[b,a];fix[b,a]=True
TOPP=box(-1335,-372,-1225,-262)   # lookout: level
m=mask(TOPP);off=np.where(m&~fix,TOP-1-HH,off);fix|=m
O=off.copy();lam=(C/36)**2
for _ in range(900):
    Q=np.pad(O,1,mode='edge');O=np.where(fix,off,(Q[:-2,1:-1]+Q[2:,1:-1]+Q[1:-1,:-2]+Q[1:-1,2:])/(4+lam))
kbase.HH=HH+O;HF=kbase.HH
if __name__=='__main__':
    for n,(w,p,s,y) in RD.items():
        g=np.abs(np.gradient(y,s));print(n,'len',round(s[-1]),'y',round(y[0]),round(y.max()),round(y[-1]),'steepest %',round(g.max()*100,1))
    print('top',round(TOP),'tunnel ground',[round(H(*p)) for p in P0[::7]])

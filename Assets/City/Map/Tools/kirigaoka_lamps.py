# v5.7: lamps, lantern poles and vending machines against the real asphalt (streets, round corners, bends, ends, ribbons, other roads) and real doors
from kirigaoka_geo import *
import shapely,sys
from collections import defaultdict
P='/home/claude/car-game/Assets/City/Map/Data/';N=json.load(open(P+'kirigaoka_buildings.json'));assert N['version']=='v5.6'
S={r['id']:(LineString(r['pts']),r['w']) for r in K['roads']}
A=[LineString(r['pts']).buffer(r['w']/2) for r in K['roads']]   # round caps and joins = BendDisc and end caps
for o in K['overlays']:
    if o['mat']=='Street': A+=[Polygon([t[:2],t[2:4],t[4:6]]).buffer(.02) for t in o['tris']]
for r in K['ribbons']:
    for a,b in zip(r['secs'],r['secs'][1:]): A.append(Polygon([(a[0],a[2]),(a[6],a[8]),(b[6],b[8]),(b[0],b[2])]).buffer(.02))
R=json.load(open(P+'roads.json'))
for r in R['roads']:
    if r.get('builder')=='kirigaoka' or r['mode'] in('tunnel','elevated'): continue
    l=LineString([(p[0],p[2]) for p in r['points']])
    if l.distance(box(*HU.bounds))<100: A.append(l.buffer(r['width']/2))
ASPH=unary_union(A);shapely.prepare(ASPH)
DOOR=dict(Kiri_ModernHouse=(2,7),Kiri_RowHouse=(-4,5),Kiri_Shop=(-2.5,2.5),Kiri_OldHouse=(0,6),Kiri_Storehouse=(-5,5),Kiri_CornerStore=(-7,7),Kiri_Apartment=(-5,5),Kiri_PlayerHome=(-99,99))
HT=shapely.STRtree([p for _,p in HB])
def indoor(pt,m):
    for i in HT.query(Point(pt[:2]).buffer(40)):
        q=HB[i][0];f=np.array(q[4:6]);u=np.array(pt[:2])-np.array(q[2:4]);d=u@f-N['kit'][q[1]][1]/2
        if 0<d<9 and DOOR[q[1]][0]-m<u@np.array([f[1],-f[0]])<DOOR[q[1]][1]+m and abs(u@np.array([f[1],-f[0]]))<N['kit'][q[1]][0]/2: return q[0]
def check(D,area=None):
    o={}
    for k in('lamps',):
        L=[(s,l) for s,v in D[k].items() for l in v if area is None or area[0]<=l[0]<area[1]]
        o=dict(n=len(L),asphalt=[l[:2] for s,l in L if ASPH.distance(Point(l[:2]))<.4],door=[(l[:2],indoor(l,.3)) for s,l in L if indoor(l,.3)])
    return o
c=check(N,N['areas']['A']);print('old data, area A:',c['n'],'on asphalt',len(c['asphalt']),'before doors',[d[1] for d in c['door']])
his=[(2309,-2109),(2726,-1379),(2828,-1958),(2531,-2243),(2323,-1337),(2387,-1371),(2519,-1377),(2170,-2496),(2328,-1198),(2276,-1365),(2651,-1529),(2322,-1382),(2454,-1395),(2558,-1399),(2616,-1025),(2524,-735),(2181,-814),(2227,-735),(2322,-1120),(2863,-728),(2358,-1716),(2888,-1996),(2888,-1780),(2523,-2359),(2685,-2427),(2183,-2227),(2864,-957),(2406,-2481),(2310,-2055),(2223,-2032),(2305,-1681)]
print('his 31 found by my check:',sum(any(np.hypot(a[0]-h[0],a[1]-h[1])<2 for a in c['asphalt']) for h in his))
# --- move what fails, keep the rest
lane=unary_union([LineString(m['lane']).buffer(15) for m in N['middles'] if m['lane']]);GW=unary_union([LineString([w[:2],w[2:4]]).buffer(1) for w in N['walls']])
LEN={1:16,2:8,3:7.7}
CW=unary_union([LineString([np.array(w[1:3])+np.array(w[4:6])*LEN[w[0]]*w[6]/2*k for k in(-1,1)]).buffer(4) for c in N['courts'] for w in c['walls']]+[LineString([p[:2],p[2:4]]).buffer(p[4]/2+2) for c in N['courts'] for p in c['paths']])
NO=unary_union([lane,CW,PU.buffer(4),unary_union(list(PK.values())).buffer(1)]);[shapely.prepare(g) for g in(NO,GW,HU)]
rd=lambda v:[round(float(x),3) for x in v]
def frame(l,s):
    s=min(max(s,.6),l.length-.6);a=np.array(l.interpolate(s).coords[0]);e=np.array(l.interpolate(s+.5).coords[0])-np.array(l.interpolate(s-.5).coords[0]);e/=np.hypot(*e);return a,e,np.array([-e[1],e[0]])
def good(p,m=1.3,h=.9):
    q=Point(p[:2]);return ASPH.distance(q)>h and not NO.contains(q) and HU.distance(q)>h and GW.distance(q)>.4 and not indoor(p,m)
allL=[];moved=dropped=0
strings=[(np.array(q[:2])+np.array([-q[3],q[2]])*i*(q[4]/2+3)) for v in N['lanterns'].values() for q in v for i in(-1,1)];vend=[v[:2] for x in N['vending'].values() for v in x]
clash=lambda p:min([np.hypot(p[0]-t[0],p[1]-t[1]) for t in strings]+[99])>3.5 and min([np.hypot(p[0]-t[0],p[1]-t[1]) for t in vend]+[99])>4.5
for k,L in N['lamps'].items():
    l,w=S[k];keep=[q for q in L if good(q,.8,.5)];new=keep[:]
    for q in L:
        if q in keep: continue
        s0=l.project(Point(q[:2]));best=None
        for o in np.arange(-30,30.5,1):
            if not 3<s0+o<l.length-3: continue
            a,e,n=frame(l,s0+o)
            for sd in(1,-1):
                for off in(1.5,2.2):
                    p=a+n*sd*(w/2+off)
                    if good(p) and clash(p) and all(np.hypot(p[0]-t[0],p[1]-t[1])>30 for t in new+allL):
                        c=abs(o)+(0 if sd*(n@(np.array(q[:2])-a))>0 else 6)+off
                        if best is None or c<best[0]: best=(c,rd((*p,*(-n*sd))))
        if best: new.append(best[1]);moved+=1
        else: dropped+=1
    N['lamps'][k]=new;allL+=new
c=check(N);print('lamps',c['n'],'moved',moved,'dropped',dropped,'| on asphalt',len(c['asphalt']),'before doors',len(c['door']))
# lantern strings
mv=dr=0
for k,L in N['lanterns'].items():
    l,w=S[k];new=[]
    ends=lambda a,n:[a+n*i*(w/2+3) for i in(-1,1)]
    fine=lambda P:all(ASPH.distance(Point(p))>.4 and not NO.contains(Point(p)) and HU.distance(Point(p))>.32 and GW.distance(Point(p))>-.1 and not indoor(p,.4) and min(np.hypot(p[0]-t[0],p[1]-t[1]) for t in allL)>2.5 for p in P)
    for q in L:
        a=np.array(q[:2]);n=np.array([-q[3],q[2]])
        if fine(ends(a,n)): new.append(q);continue
        s0=l.project(Point(q[:2]));b=None
        for o in np.arange(-30,30.5,1):
            if not 10<s0+o<l.length-10: continue
            a,e,n=frame(l,s0+o)
            if fine(ends(a,n)) and all(np.hypot(*(a-np.array(t[:2])))>40 for t in new) and (b is None or abs(o)<b[0]): b=(abs(o),rd((*a,*e))+[w])
        if b: new.append(b[1]);mv+=1
        else: dr+=1
    N['lanterns'][k]=new
print('strings',sum(map(len,N['lanterns'].values())),'moved',mv,'dropped',dr)
# vending machines: 4 wide x 3 deep, clear of asphalt, houses' fronts and doors
dv=0
for k,L in list(N['vending'].items()):
    ok=[]
    for v in L:
        p,f=np.array(v[:2]),np.array(v[2:]);r=np.array([-f[1],f[0]]);b=Polygon([p+r*i*2+f*j*1.6 for i,j in((-1,-1),(1,-1),(1,1),(-1,1))])
        why=[]
        for i in HT.query(Point(p).buffer(40)):
            q=HB[i][0];g=np.array(q[4:6]);u=p-np.array(q[2:4]);d=u@g-N['kit'][q[1]][1]/2;x=u@np.array([g[1],-g[0]]);hw=N['kit'][q[1]][0]/2
            if 0<d<9 and abs(x)<hw+1.5: why.append((q[0],q[1][5:],round(d,1),round(abs(x)-hw,1)))
        front=any(w[3]<-2.5 for w in why) or bool(indoor(p,2.2))
        if b.intersection(ASPH).area<.7 and not front and b.distance(HU)>.1: ok.append(v)
        else: dv+=1;print('  out',[round(z) for z in p],round(b.intersection(ASPH).area,1),why,round(b.distance(HU),2))
    if ok: N['vending'][k]=ok
    else: del N['vending'][k]
print('vending',sum(map(len,N['vending'].values())),'removed',dv)
for a,(u,v) in N['areas'].items(): print(a,{k:sum(u<=q[0]<v for L in N[k].values() for q in L) for k in('lamps','lanterns','vending')},'houses',sum(u<=b[2]<v and b[1]!='Kiri_PlayerHome' for b in N['buildings']),'middles',sum(u<=m['x']<v for m in N['middles']),'walls',sum(u<=(w[0]+w[2])/2<v for w in N['walls']))
# houses and garden walls against the real asphalt, whole district
h=[(q[0],round(p.intersection(ASPH).area,1)) for q,p in HB if p.intersection(ASPH).area>.5];g=[(w[4],[round(x) for x in w[:4]],round(LineString([w[:2],w[2:4]]).buffer(.5,cap_style=2).intersection(ASPH).area,1)) for w in N['walls'] if LineString([w[:2],w[2:4]]).buffer(.5,cap_style=2).intersection(ASPH).area>.5];print('houses on asphalt',h,'garden walls',len(g),g[:6])
t=[(m['id'],q[:2]) for m in N['middles'] for q in m['trees'] if ASPH.distance(Point(q[:2]))<1.5];print('trees on asphalt',t)
N['version']='v5.7';json.dump(N,open('kirigaoka_buildings.json','w'),separators=(',',':'))

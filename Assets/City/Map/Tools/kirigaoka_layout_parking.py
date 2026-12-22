import json,numpy as np
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
D=json.load(open('kirigaoka_buildings.json'));J=json.load(open('parkspots.json'));M={m['id']:m for m in D['middles']}
def hp(q):
    w,d,_=D['kit'][q[1]];f=np.array(q[4:6]);r=np.array([-f[1],f[0]]);c=np.array(q[2:4]);return Polygon([c+r*a*w/2+f*e*d/2 for a,e in((-1,-1),(1,-1),(1,1),(-1,1))])
HU=unary_union([hp(q) for q in D['buildings']]);WU=unary_union([LineString([w[:2],w[2:4]]).buffer(1.2) for w in D['walls']])
MK=json.load(open('/home/claude/mapgen/out/markers.json'));PADS=[]
for p in MK['dealership_plots']:
    f=np.array([p['look'][0],p['look'][2]]);r=np.array([-f[1],f[0]]);c=np.array([p['pos'][0],p['pos'][2]]);PADS.append(Polygon([c+r*i*55+f*j*60 for i,j in((-1,-1),(1,-1),(1,1),(-1,1))]))
PADS=unary_union(PADS)
rc=lambda c,u,v,w,l:Polygon([c+u*i*w/2+v*j*l/2 for i,j in((-1,-1),(1,-1),(1,1),(-1,1))])
out=[]
for n,(m,k) in dict(A=('M008','beside'),B=('M003','beside'),C=('M026','full'),D=('M024','full')).items():
    _,w,l,a,x,z=J[m][k];t=np.radians(a);u=np.array([np.cos(t),np.sin(t)]);v=np.array([-np.sin(t),np.cos(t)]);c0=np.array([x,z]);md=M[m]
    lane=LineString(md['lane']);bad=unary_union([HU.buffer(2.5),WU.buffer(1),PADS.buffer(6)]+([lane.buffer(12)] if k=='beside' else []));best=None
    for dx in range(-16,17,2):
        for dz in range(-16,17,2):
            for sw in range(0,41,2):
                for sl in range(0,41,2):
                    W,L=w+4-sw,l+4-sl
                    if best and W*L<=best[0]: continue
                    if not rc(c0+u*dx+v*dz,u,v,W,L).intersects(bad): best=(W*L,c0+u*dx+v*dz,W,L)
    _,c,W,L=best
    if W>L: u,v,W,L=v,-u,L,W
    R=rc(c,u,v,W,L);links=[]
    if k=='beside':   # two paved entrances from the shortcut
        for s in(-.3,.3):
            p=c+v*L*s;q=np.array(lane.interpolate(lane.project(Point(p))).coords[0]);sg=np.sign((q-c)@u);e=c+u*sg*(W/2-3)+v*L*s;ln=LineString([e,e+u*sg*220]).intersection(lane)
            if not ln.is_empty: links.append([*e,*np.array((ln if ln.geom_type=='Point' else ln.geoms[0]).coords[0])])
    # bays 10 x 20 along both long sides, plus a double row in the middle where there is room; none across the shortcut or an entrance
    keep=unary_union(([lane.buffer(14)] if k=='full' else [])+[LineString([l2[:2],l2[2:]]).buffer(15) for l2 in links] or [Point(0,0)])
    rows=[(-W/2+10.5,20),(W/2-10.5,20)]+([(0,40)] if W>=130 else []);lines=[];bays=0
    for off,d in rows:
        nb=int((L-(4 if d==20 else 56))//10);prev=False
        for i in range(nb+1):
            s=(i-nb/2)*10;p=c+u*off+v*s;ln=LineString([p-u*d/2,p+u*d/2]);clear=not ln.buffer(.5).intersects(keep)
            if clear: lines.append([round(float(q),2) for q in(*(p-u*d/2),*(p+u*d/2))]);bays+=(1 if d==20 else 2) if prev else 0
            prev=clear
    md['trees']=[t for t in md['trees'] if R.distance(Point(t[:2]))>9 and all(LineString([q[:2],q[2:]]).distance(Point(t[:2]))>18 for q in links)]
    if md.get('pond') and R.distance(Point(md['pond'][:2]))<md['pond'][2]+3: md['pond']=None
    out.append(dict(id='P_'+n,middle=m,x=round(float(c[0]),2),z=round(float(c[1]),2),ux=round(float(u[0]),4),uz=round(float(u[1]),4),w=round(float(W),1),l=round(float(L),1),links=[[round(float(q),2) for q in g] for g in links],lines=lines,bays=bays))
    print(n,m,'size',W,'x',L,'bays',bays,'entrances',len(links) or 'shortcut runs through','to house',round(R.distance(HU),1),'to dealership',round(R.distance(PADS),1),'pond',bool(md.get('pond')),'trees',len(md['trees']),'link hits house',any(LineString([q[:2],q[2:]]).buffer(12).intersects(HU) for q in links))
D['parking']=out;D['version']='v5.2';json.dump(D,open('kirigaoka_buildings.json','w'),separators=(',',':'))

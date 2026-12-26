# Data for Midtown M2, the rest of the district: Data/midtown_district.json. Moves two towers out of midtown.json. Run by Claude in chat only.
import sys,pickle,collections;sys.path.insert(0,'/home/claude/mid')
from base import *
items,zones,KIT,lanes0=pickle.load(open('/home/claude/mid/lay.pkl','rb'))
def rect(x,z,f,w,d):
    f=np.array(f,float);r=np.array([-f[1],f[0]]);c=np.array([x,z]);return Polygon([c+r*a*w/2+f*q*d/2 for a,q in((-1,-1),(1,-1),(1,1),(-1,1))])
it=[(k,round(float(x),1),round(float(z),1),f) for k,x,z,f in items if not 1080<z<1535]
m1=json.load(open(D+'midtown.json'));mv=[b for b in m1['buildings'] if b[1:3] in([-171.9,1114.8],[-52,1128.8])]
m1['buildings']=[b for b in m1['buildings'] if b not in mv]
bl=[]
for k,x,z,f in it: bl.append(['Shin_ParkingGarage' if k=='Garage' else 'Mid_'+k,x,z,*f])
bl+=mv if mv else [['Mid_Office',-171.9,1114.8,0,-1],['Mid_Round',-52,1128.8,1,0]]
SZ={**{'Mid_'+k:v[:2] for k,v in KIT.items()},'Shin_ParkingGarage':(150,100)}
T=[rect(b[1],b[2],b[3:5],*SZ[b[0]]) for b in bl]
RS=[(r,l) for r,l in rd if r['mode'] in('ground','bridge') and l.intersects(box(-420,480,330,2800))]
road=unary_union([l.buffer(r['width']/2) for r,l in RS])
lanes=[]
for l in lanes0[1:]:
    q=l.difference(road.buffer(-.5));q=max(getattr(q,'geoms',[q]),key=lambda g:g.length);lanes.append(dict(w=28,p=[[round(v,1) for v in c] for c in q.coords]))
g=[b for b in bl if b[0]=='Shin_ParkingGarage'][0]
q=LineString([(g[1]-50.5,g[2]),(-330,g[2])]).difference(road.buffer(-.5));q=max(getattr(q,'geoms',[q]),key=lambda g:g.length)
drive=dict(w=48,p=[[round(v,1) for v in c] for c in q.coords])
LA=[LineString(l['p']).buffer(l['w']/2,cap_style='flat',join_style='mitre') for l in lanes+[drive]]
for i,t in enumerate(T):
    if t.intersects(road): print('ON ROAD',bl[i],round(t.intersection(road).area))
    for j in range(i+1,len(T)):
        if t.distance(T[j])<8: print('close',bl[i][:3],bl[j][:3],round(t.distance(T[j]),1))
    for l in LA:
        if bl[i][0] not in('Mid_Gate','Shin_ParkingGarage') and t.distance(l)<1.5: print('lane',bl[i][:3],round(t.distance(l),1))
cut=box(-70,1884,330,1996);M1=box(-300,1080,290,1502)
Tu=unary_union(T);Lu=unary_union(LA)
trees=[];lamps=[]
def free(p,r): return p.distance(Tu)>r and p.distance(Lu)>r+.8 and p.distance(road)>r+.5 and not p.within(cut.buffer(6)) and not p.within(M1.buffer(8))
for l in lanes:
    s=LineString(l['p'])
    for k,d in enumerate(np.arange(16,s.length-10,34)):
        a,b=[np.array(s.interpolate(d+o).coords[0]) for o in(0,2)];t=(b-a)/np.hypot(*(b-a));n=np.array([-t[1],t[0]])
        for sg in(-1,1):
            p=a+n*sg*20.5
            if k%2==0 and free(Point(p),5): trees.append([round(p[0],1),round(p[1],1)])
        p=a+n*(1 if k%4<2 else -1)*15.6
        if k%2==1 and free(Point(p),.6): lamps.append([round(p[0],1),round(p[1],1),*[round(v,2) for v in(-n*(1 if k%4<2 else -1))]])
for r,l in RS:
    if r['id'] not in('central_ave','ring_frontage','midtown_1','midtown_2','midtown_3','midtown_n1','midtown_n2','midtown_n2_2'): continue
    for sg in(-1,1):
        for d in np.arange(30,l.length-20,72):
            a,b=[np.array(l.interpolate(d+o).coords[0]) for o in(0,2)];t=(b-a)/np.hypot(*(b-a));n=np.array([-t[1],t[0]])*sg;p=a+n*(r['width']/2+2.4)
            if not box(-306,545,292,2700).contains(Point(p)): continue
            if free(Point(p),1): lamps.append([round(p[0],1),round(p[1],1),*[round(v,2) for v in -n]])
keep=[]
for l in lamps:
    if all(math.hypot(l[0]-k[0],l[1]-k[1])>26 for k in keep) and all(math.hypot(l[0]-k[0],l[1]-k[1])>7 for k in trees): keep.append(l)
lamps=keep
json.dump(m1,open(D+'midtown.json','w'))
json.dump(dict(note='Midtown M2, the rest of the district. x, z in studs; buildings: name, x, z, front x, front z. Made by Tools/midtown/district.py',buildings=bl,lanes=lanes,drive=drive,trees=trees,lamps=lamps),open(D+'midtown_district.json','w'))
print(collections.Counter(b[0] for b in bl),len(bl));print(lanes,drive);print(len(trees),'trees',len(lamps),'lamps; m1 towers',len(m1['buildings']))

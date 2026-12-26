# Tekko Yard layout: places every model on the real streets. Run by Claude in chat only.
import sys;sys.path.insert(0,'/home/claude/mid')
from base import *
import random,collections
from shapely import affinity
from shapely.prepared import prep
random.seed(11)
SZ=dict(Hall=(120,260),Furnace=(70,70),Chimney=(22,22),Silos=(72,22),Tank=(54,54),Columns=(80,40),Sphere=(42,42),Cooling=(104,104),Turbine=(190,76),Workshop=(150,52),ScrapCrane=(105,60),Crusher=(34,22),Stack=(17,9),Diner=(70,30),Truck=(48,9.3),Pylon=(68,24),YardCrane=(186,48),Coils=(60,24),Coal=(46,46),Water=(34,34),Tree=(16,16),Mast=(5,5),Drift=(170,134),Fuel=(84,48),Cube=(30,20),Tyres=(9,9),Pallets=(28,18))
RND={'Furnace','Chimney','Tank','Sphere','Cooling','Coal','Water','Tree','Mast','Drift','Tyres'}
B4=box(-4740,2380,-2060,3900)
RS=[(r,l) for r,l in rd if r['mode'] in('ground','bridge') and l.intersects(B4)]
NEW=[LineString([(-3716,3170),(-3728,3300),(-3700,3450),(-3712,3610)]),LineString([(-2822,3140),(-2836,3300),(-2806,3470),(-2816,3612)])]
from scipy.interpolate import splprep,splev
def smooth(l):
    p=np.array(l.coords);t,_=splprep(p.T,s=0,k=3);return LineString(np.array(splev(np.linspace(0,1,40),t)).T)
NEW=[smooth(l) for l in NEW]
road=unary_union([l.buffer(r['width']/2) for r,l in RS]+[l.buffer(22) for l in NEW])
walk=unary_union([l.buffer(r['width']/2+(17 if r['width']>=48 else 10)) for r,l in RS]+[l.buffer(28) for l in NEW])
plots=unary_union([box(-4192-57,3098-62,-4192+57,3098+62),box(-2940-60,3244-66,-2940+60,3244+66)])
spawn=unary_union([Point(*p).buffer(16) for p in((-2672,3662),(-3208,3347),(-4160,3178),(-2419,2927),(-3347,2648))])
sand=[(-4750,3835),(-4000,3880),(-3500,3930),(-3000,3985),(-2500,4060),(-2000,4140)]
land=Polygon([(-4738,2400)]+[(-2060,2400)]+[(-2060,3900)]+[(x,z-14) for x,z in reversed(sand)])
farm=box(-4078,2300,-2380,2486);free=land.difference(walk).difference(plots).difference(farm)
TRACK=LineString([(-4262,2889),(-3900,2889),(-3560,2890),(-3184,2888)]);TR=TRACK.buffer(10)
items=[];geo=[]
def shp(n,x,z,a,pad=0):
    w,d=SZ[n]
    return Point(x,z).buffer(w/2+pad) if n in RND else affinity.translate(affinity.rotate(box(-w/2-pad,-d/2-pad,w/2+pad,d/2+pad),-a,origin=(0,0)),x,z)
def fits(q,gap,zone):
    if not zone.contains(q): return False
    qq=q.buffer(gap)
    return not any(qq.intersects(g) for g in geo)
def put(n,x,z,a=0,force=False,gap=8):
    q=shp(n,x,z,a)
    if not force and not fits(q,gap,free): print('NO',n,x,z,round(q.difference(free).area),[items[i][:3] for i,g in enumerate(geo) if g.distance(q)<gap]);return
    items.append((n,round(x,1),round(z,1),round(a%360,1)));geo.append(q)
def fill(zone,n,count,ang,gap=14,near=None,tries=900,jit=4,edge=False):
    """scatter: natural clusters, turned with the zone, a little uneven"""
    z=zone.intersection(free).buffer(-1);x0,z0,x1,z1=z.bounds;got=0
    for _ in range(count):
        best=None
        for _ in range(tries):
            x,y=random.uniform(x0,x1),random.uniform(z0,z1);a=ang+random.choice((0,90,180,270))+random.uniform(-jit,jit);q=shp(n,x,y,a)
            if not z.contains(q): continue
            qq=q.buffer(gap)
            if any(qq.intersects(g) for g in geo): continue
            same=[g.distance(q) for g,i in zip(geo,items) if i[0]==n and z.intersects(g)]
            s=(min(same) if same else (Point(x,y).distance(Point(*near)) if near else random.uniform(0,60)))
            if near and same: s+=.3*Point(x,y).distance(Point(*near))
            if edge: s+=1.5*z.boundary.distance(q)
            s+=random.uniform(0,14)
            if best is None or s<best[0]: best=(s,x,y,a)
        if best: items.append((n,round(best[1],1),round(best[2],1),round(best[3]%360,1)));geo.append(shp(n,*best[1:]));got+=1
    return got
Zn=dict(steel=box(-4290,2650,-3745,2880),yard=box(-4125,2965,-3745,3170),ref=box(-3705,2650,-3150,2880),oil=box(-3705,2965,-3150,3170),scrap=box(-4435,3210,-3735,3600),power=box(-3690,3210,-3225,3600),
 gas=box(-3250,3180,-2845,3600),drift=box(-2800,3180,-2090,3640),depot=box(-3130,2650,-2430,2850),lorry=box(-3130,2885,-2430,3090),
 north=box(-4430,2486,-2400,2608),west=box(-4738,2400,-4490,3820),coast=box(-4738,3664,-2090,4000),east=box(-2400,2600,-2140,3110),wgate=box(-4440,2640,-4325,3180))
PIPES=[]
def run(x,z,a,kinds):
    d=np.array([math.cos(math.radians(a)),math.sin(math.radians(a))]);p=np.array([x,z],float)
    for k in kinds:
        L=72 if k==2 else 34;c=p+d*L/2;PIPES.append(('Pipe_V%d'%k,round(c[0],1),round(c[1],1),a));geo.append(affinity.translate(affinity.rotate(box(-L/2,-9,L/2,9),a,origin=(0,0)),*c));items.append(('PIPE',*c,a));p=p+d*L
run(-3860,2830,0,[1]*3+[2]+[1]*2);run(-3621,2840,90,[2,2,1]);run(-3300,2832,90,[2,2]) ;run(-3545,3112,90,[1,2,1,1]);run(-3190,2990,180,[1]*3)
geo.append(TR);items.append(('Track',0,0,0))
# steelworks: the big hall lies along the street, furnace and chimneys behind each other, not in a row
put('Hall',-4124,2748,90)
HL=box(-3994,2731,-3735,2765);geo.append(HL);items.append(('PIPE',0,0,0));HT=box(-3790,2712,-3758,2733);geo.append(HT);items.append(('PIPE',0,0,0))   # the way out of the hall to the cross street stays free
put('Furnace',-3944,2811);put('Chimney',-3950,2704);put('Chimney',-3902,2711);put('Chimney',-3858,2697)
put('Silos',-3838,2788,6);put('Water',-3788,2794);fill(Zn['steel'],'Silos',1,4,8,(-3800,2700))
fill(Zn['steel'],'Coal',2,0,6,(-4040,2850));fill(Zn['steel'],'Coils',2,0,8,(-4200,2850));fill(Zn['steel'],'Pallets',3,0,6)
# steel yard: rolling mill, crane, coils
put('YardCrane',-4006,3012,3);put('Coils',-4050,3011,3,True);put('Coils',-3975,3014,3,True);put('Turbine',-3985,3094,4)
fill(Zn['yard'],'Coils',5,4,8,(-3850,3010));fill(Zn['yard'],'Silos',1,4,8);fill(Zn['yard'],'Pallets',4,4,6)
# refinery, turned 10 degrees
r0=10
put('Columns',-3390,2745,r0);put('Columns',-3280,2720,r0);put('Columns',-3478,2812,r0+90);put('Chimney',-3215,2760)
fill(Zn['ref'],'Sphere',5,r0,12,(-3330,2830));fill(Zn['ref'],'Tank',4,r0,12,(-3630,2730));fill(Zn['ref'],'Silos',2,r0,10);fill(Zn['ref'],'Water',1,0,8);fill(Zn['ref'],'Pallets',3,r0,5)
# oil tanks in uneven groups
fill(Zn['oil'],'Tank',12,0,10,(-3560,3060));fill(Zn['oil'],'Silos',1,-6,8);fill(Zn['oil'],'Pallets',2,0,5)
# power station
put('Cooling',-3610,3330);put('Cooling',-3490,3410);fill(Zn['power'],'Turbine',1,97,14,(-3390,3300));put('Chimney',-3520,3270)
fill(Zn['power'],'Turbine',1,8,14,(-3420,3530));fill(Zn['power'],'Pylon',2,8,10,(-3620,3480));fill(Zn['power'],'Coal',2,0,8,(-3570,3540));fill(Zn['power'],'Silos',1,8,10)
# gas works beside the second dealership
fill(Zn['gas'],'Sphere',5,-14,12,(-3080,3420));fill(Zn['gas'],'Columns',2,-14,14,(-2960,3480));fill(Zn['gas'],'Tank',4,0,12,(-3040,3540));fill(Zn['gas'],'Chimney',1,0,12);fill(Zn['gas'],'Workshop',1,-14,14)
# scrapyard: workshop, crane, then piles that leave crooked lanes
put('Workshop',-3830,3470,96);put('ScrapCrane',-3950,3330,12);put('Crusher',-3870,3300,8);put('Workshop',-4340,3240,3) if False else None
fill(Zn['scrap'],'Cube',4,20,8,(-3890,3560));fill(Zn['scrap'],'Tyres',14,0,1.5,(-4030,3260));fill(Zn['scrap'],'Mast',4,0,30)
for c in((-4070,3340),(-4220,3300),(-4330,3420),(-4150,3470),(-4010,3520),(-4280,3550)): fill(Point(*c).buffer(105).intersection(Zn['scrap']),'Stack',15,random.uniform(0,90),9,c,260,16)
# trucks
put('Turbine',-2962,2750,2);put('Turbine',-2560,2760,-3);put('Fuel',-2690,3010,4)
fill(Zn['depot'],'Pallets',7,0,5,(-2860,2740))
for cx,cz,a,n in((-2800,2715,88,9),(-3000,2930,84,8),(-2830,3045,95,9),(-2620,2930,90,8),(-2540,3040,86,6)):
    for i in range(n):
        x=cx+(i-n/2)*17+random.uniform(-1.5,1.5);z=cz+random.uniform(-3,3)
        if random.random()<.86 and fits(shp('Truck',x,z,a),2.5,free): put('Truck',x,z,a+random.uniform(-2.5,2.5),gap=2)
fill(Zn['lorry'],'Mast',5,0,60);fill(Zn['lorry'],'Workshop',1,3,12)
# drift pad and diner by the highway
put('Drift',-2560,3420);put('Diner',-2720,3330,80);put('Fuel',-2710,3470,85);fill(Zn['drift'],'Mast',6,0,40,(-2560,3420));fill(Zn['drift'],'Turbine',2,-8,16,(-2280,3300),edge=True);fill(Zn['drift'],'Workshop',1,8,14)
for i in range(7):
    x,z=-2330+i*17,3480;put('Truck',x,z,84,gap=2) if fits(shp('Truck',x,z,84),2.5,free) else None
# north strip, facing the loop
for i,(x,k,a) in enumerate(((-4310,'Turbine',2),(-4100,'Workshop',0),(-3900,'Turbine',-2),(-3600,'Workshop',1),(-3395,'Turbine',0),(-2990,'Turbine',1),(-2770,'Workshop',-3),(-2540,'Turbine',-2))): put(k,x,2546+random.uniform(-6,6),180+a) if fits(shp(k,x,2546,a),8,free) else fill(box(x-130,2486,x+130,2610),k,1,a,8)
fill(Zn['north'],'Silos',5,0,9);fill(Zn['north'],'Water',2,0,9);fill(Zn['north'],'Tank',5,0,9)
# west strip by the map's edge: tank farm, old mill, power line
fill(Zn['west'].intersection(box(-4738,2420,-4400,2780)),'Tank',9,0,10,(-4620,2560));fill(Zn['west'],'Turbine',4,88,14,None,edge=True);fill(Zn['west'],'Columns',2,84,14,(-4610,2900));fill(Zn['west'],'Chimney',3,0,14,(-4640,3060));fill(Zn['west'],'Furnace',1,0,14,(-4620,3130))
fill(Zn['west'],'Sphere',3,0,12,(-4610,3400));fill(Zn['west'],'Silos',4,85,10);fill(Zn['west'],'Coal',3,0,8);fill(Zn['west'],'Pylon',3,90,10)
# coast
fill(Zn['coast'].intersection(box(-4700,3600,-4050,4000)),'Tank',8,0,11,(-4450,3750));fill(Zn['coast'].intersection(box(-4000,3600,-3400,4000)),'Turbine',2,2,14);fill(Zn['coast'].intersection(box(-4000,3600,-3200,4000)),'Columns',2,-5,14,(-3600,3780));fill(Zn['coast'].intersection(box(-3400,3600,-2500,4000)),'Cooling',1,0,16,(-3080,3800));fill(Zn['coast'].intersection(box(-3400,3600,-2700,4000)),'Turbine',2,5,16)
fill(Zn['coast'],'Sphere',4,0,12,(-2700,3800));fill(Zn['coast'],'Chimney',3,0,16);fill(Zn['coast'],'Silos',4,0,12);fill(Zn['coast'],'Workshop',2,3,14);fill(Zn['coast'],'Pylon',4,0,14)
# east, towards Nishi: quieter
fill(Zn['east'],'Turbine',2,87,14);fill(Zn['east'],'Workshop',1,90,14);fill(Zn['east'],'Tank',2,0,12);fill(Zn['east'],'Silos',2,88,10)
fill(Zn['wgate'],'Silos',2,90,8);fill(Zn['wgate'],'Mast',2,0,30)
# trees where nothing stands, most at the edges
for z,n in(('west',26),('coast',44),('north',26),('east',18),('gas',12),('drift',26),('wgate',8),('power',8),('depot',5),('lorry',5)): fill(Zn[z],'Tree',n,0,4,None,60)
k_=[i for i,t in enumerate(items) if t[0] not in('Track','PIPE')];geo=[geo[i] for i in k_];items=[items[i] for i in k_]
for i in range(26):
    x,z=random.uniform(-3080,-2470),random.uniform(2915,3070)
    q=shp('Truck',x,z,90)
    if fits(q,3,free) and not any(q.intersects(p) for p in geo): items.append(('Truck',round(x,1),round(z,1),round(90+random.uniform(-3,3),1)));geo.append(q)
pg=[affinity.translate(affinity.rotate(box(-(36 if p[0][-1]=='2' else 17),-9,(36 if p[0][-1]=='2' else 17),9),p[3],origin=(0,0)),p[1],p[2]) for p in PIPES]
for p,q in zip(PIPES,pg):
    if p[0]=='Pipe_V1' and q.intersects(road): print('pipe leg on road',p)
bad=[(items[i][:3]) for i in range(len(items)) if geo[i].intersects(road)]
print('on road',bad);C_=collections.Counter(i[0] for i in items);print(C_,sum(C_.values()))
# fences: pieces of 20 along the blocks, with openings
fences=[]
allg=unary_union([g.buffer(3) for g in geo]+[g.buffer(3) for g in pg]+[HL.buffer(4),HT.buffer(3),box(-4320,2729,-3700,2767),plots.buffer(20),spawn])
for z in('steel','yard','ref','oil','scrap','power','gas','depot'):
    P_=Zn[z].intersection(free).buffer(-3).simplify(4)
    for p in getattr(P_,'geoms',[P_]):
        if p.area<8000: continue
        L=p.exterior;d=random.uniform(0,60)
        while d<L.length-20:
            on=random.uniform(90,190);e=min(d+on,L.length)
            while d+20<=e:
                q0,q1=L.interpolate(d),L.interpolate(d+20);sg=LineString([q0,q1])
                if sg.length>18.5 and not sg.intersects(allg) and not sg.intersects(TR.buffer(-3)): fences.append([round(v,1) for v in(q0.x,q0.y,q1.x,q1.y)])
                d+=20
            d=e+random.uniform(44,90)
lamps=[]
for r,l in RS+[({'width':44,'id':'new%d'%i},l) for i,l in enumerate(NEW)]:
    if r['id'] in('nishi_1','ginmon_ug','ginmon_x1'): continue
    for sg in(-1,1):
        for d in np.arange(20 if sg>0 else 56,l.length-10,78):
            A,B=[np.array(l.interpolate(d+o).coords[0]) for o in(0,2)];t=(B-A)/np.hypot(*(B-A));n=np.array([-t[1],t[0]])*sg;q=A+n*(r['width']/2+2.4);pt=Point(q)
            if not B4.contains(pt) or pt.distance(road)<1.5 or pt.distance(HL)<4 or box(-4320,2728,-3700,2768).contains(pt) or any(pt.distance(g)<2.5 for g in geo+pg) or pt.distance(plots)<1 or any(math.hypot(q[0]-m[0],q[1]-m[1])<34 for m in lamps): continue
            lamps.append([round(v,2) for v in(*q,*(-n))])
yard=unary_union([q.buffer(26) for q,i in zip(geo,items) if i[0] not in('Tree','Pylon')]+[HL.buffer(10)]).buffer(14).buffer(-22).intersection(land)
PART={1:[[-4308,2624,-3724,3188]],2:[[-3724,2624,-2428,3188]],3:[[-4748,3188,-3224,4000],[-4748,2392,-4308,3188]],4:[[-4308,2392,-2080,2624],[-3224,3188,-2080,4000],[-2428,2624,-2080,3188]]}
def part(x,z): return next((k for k,v in PART.items() for b in v if b[0]<=x<b[2] and b[1]<=z<b[3]),None)
def runs(poly):
    out={k:[] for k in PART}
    pp=prep(poly)
    for k,v in PART.items():
        for x0,z0,x1,z1 in v:
            for z in range(z0,z1,4):
                st=None
                for x in range(x0,x1+4,4):
                    on=x<x1 and pp.contains(Point(x+2,z+2))
                    if on and st is None: st=x
                    if not on and st is not None: out[k].append([z,st,x]);st=None
    return out
grass=free.difference(yard).difference(walk.buffer(3))
data=dict(parts=PART,yard=runs(yard.difference(road.buffer(6))),grass=runs(grass),items=[[part(x,z),n,float(x),float(z),float(a)] for n,x,z,a in items],pipes=[[part(x,z),n,float(x),float(z),a] for n,x,z,a in PIPES],fences=[[part(f[0],f[1]),*f] for f in fences],lamps=[[part(l[0],l[1]),*[float(v) for v in l]] for l in lamps])
data['streets']=[[3,'tekko_cross_s',44,[[round(x,1),round(z,1)] for x,z in NEW[0].difference(unary_union([l.buffer(r['width']/2-.5) for r,l in RS])).coords]],[4,'tekko_gas_st',44,[[round(x,1),round(z,1)] for x,z in NEW[1].difference(unary_union([l.buffer(r['width']/2-.5) for r,l in RS])).coords]]]
hr=[l for r,l in RS if r['id']=='tekko_loop'][0];cr=[l for r,l in RS if r['id']=='tekko_cross'][0]
xl=max(p.x for p in getattr(hr.intersection(LineString([(-4400,2748),(-4200,2748)])),'geoms',[hr.intersection(LineString([(-4400,2748),(-4200,2748)]))]));xc=cr.intersection(LineString([(-3900,2748),(-3600,2748)])).x
data['hall']=dict(part=1,x0=-4254,x1=-3994,z=2748,lane=[[xl+23.5,2748],[xc-23.5,2748]]);data['track']=[-4262,-3184,2889];data['train']=[-3962,2889]
import pickle;pickle.dump(dict(pipes=PIPES,items=items,geo=geo,new=NEW,track=TRACK,fences=fences,lamps=lamps,data=data,walk=walk,road=road,free=free,zones=Zn),open('/home/claude/tek/lay.pkl','wb'))

json.dump(data,open(D+'tekko.json','w'),separators=(',',':'));print(len(fences),'fences',len(lamps),'lamps',data['hall'],{k:len(v) for k,v in data['yard'].items()},collections.Counter(i[0] for i in data['items']),[i for i in data['items'] if i[0] is None])
import os;print(os.path.getsize(D+'tekko.json'))

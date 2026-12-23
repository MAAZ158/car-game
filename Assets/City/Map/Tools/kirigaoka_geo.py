import json,numpy as np
from shapely.geometry import Polygon,LineString,Point,box
from shapely.ops import unary_union
D=json.load(open('/home/claude/car-game/Assets/City/Map/Data/kirigaoka_buildings.json'));K=json.load(open('/home/claude/car-game/Assets/City/Map/Data/kirigaoka.json'));MK=json.load(open('/home/claude/car-game/Assets/City/Map/Data/markers.json'));H=json.load(open('houses2.json'))
pl=D['plane'];Y=lambda x,z:pl['gx']*(x-pl['x0'])+pl['gz']*(z-pl['z0'])+pl['y']
def fr(x,z,fx,fz,w,a,b): r=np.array([-fz,fx]);f=np.array([fx,fz]);c=np.array([x,z]);return Polygon([c+r*i*w/2+f*j for i,j in((-1,-a),(1,-a),(1,b),(-1,b))])
hp=lambda q:fr(*q[2:6],D['kit'][q[1]][0],D['kit'][q[1]][1]/2,D['kit'][q[1]][1]/2)
HB=[(q,hp(q)) for q in D['buildings']];HU=unary_union([p for _,p in HB])
WU=unary_union([LineString([w[:2],w[2:4]]).buffer(1) for w in D['walls']])
RD={r['id']:LineString(r['pts']).buffer(r['w']/2,cap_style=2) for r in K['roads']};RU=unary_union(list(RD.values()))
PAD={p['id']:fr(p['pos'][0],p['pos'][2],p['look'][0],p['look'][2],110,60,60) for p in MK['dealership_plots']};PU=unary_union(list(PAD.values()))
PK={q['id']:Polygon([np.array([q['x'],q['z']])+np.array([q['ux'],q['uz']])*i*q['w']/2+np.array([-q['uz'],q['ux']])*j*q['l']/2 for i,j in((-1,-1),(1,-1),(1,1),(-1,1))]) for q in D['parking']}
MID={m['id']:unary_union([Polygon([t[:2],t[2:4],t[4:]]).buffer(.02) for t in m['tris']]) for m in D['middles']}

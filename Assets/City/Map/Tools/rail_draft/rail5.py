# N4: writes Data/shinbaya_rail.json and takes the four corner buildings out of shinbaya_buildings.json
import re
from rail4 import *
N=np.arange(0,LEN,10.);p=[[round(float(v),2) for v in(at(s)[0][0],Y(s),at(s)[0][1])] for s in N]
json.dump(dict(note='N4 railway, approved 25 Dec 2026. line: x, underside of the deck, z every 10 studs. supports: distance along the line, offsets of the pillars to the right (x -tz, z tx). station: distance of its middle, side, pieces, spacing. gone: buildings that make room',
 length=round(float(l.length),1),line=p,supports=[[round(s,1),[round(float(v),1) for v in(w if t=='portal' else (0,))]] for s,t,w in sup],station=dict(at=1890,side=1,n=4,step=46),bend=[1780,2100],gone=[list(h) for h in hit]),open(D+'shinbaya_rail.json','w'),separators=(',',':'))
s=open(D+'shinbaya_buildings.json').read();o=json.loads(s);n0=len(o['buildings']);o['buildings']=[b for b in o['buildings'] if [b[0],round(b[1]),round(b[3])] not in [list(h) for h in hit]];print('buildings',n0,len(o['buildings']))
json.dump(o,open(D+'shinbaya_buildings.json','w'),separators=(',',':'),ensure_ascii=False)

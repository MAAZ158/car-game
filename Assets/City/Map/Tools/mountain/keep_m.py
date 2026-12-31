# The middle's trees and things stay as they were built and corrected (first export, commit e1c0221); only what stands on the larger paddock goes
import json,pickle,subprocess
from shapely.geometry import Point
D='/home/claude/car-game/Assets/City/Map/Data/';new=json.load(open(D+'mountain_m3.json'));old=json.loads(subprocess.check_output(['git','-C','/home/claude/car-game','show','e1c0221:Assets/City/Map/Data/mountain_m3.json']))
A=pickle.load(open('exp_m.pkl','rb'))['A'];n0=len(old['trees'])
def ok(q,r): return A.distance(Point(q[0],q[1]))>r
low={1:10.8,2:10.8,3:24,4:31,5:10.5,6:7.4};RAD={1:19,2:15,3:16,4:13,5:15,6:14}
import math
near=lambda q:abs(q[0]-54)<90 and abs(q[1]+3543)<80
old['trees']=[t for t in old['trees'] if not near(t) or ok(t,8+2*t[3]) and (low[t[2]]*t[3]>14.6 or ok(t,RAD[t[2]]*t[3]+1.5))]
for k,r in(('rock',6),('log',9),('bush',4),('lamp',2)): m=len(old[k]);old[k]=[q for q in old[k] if not near(q) or ok(q,r)];print(k,m,len(old[k]))
for k in('stairs','cabins','paddock','rest'): old[k]=new[k]
print('trees',n0,len(old['trees']));json.dump(old,open(D+'mountain_m3.json','w'),separators=(',',':'))

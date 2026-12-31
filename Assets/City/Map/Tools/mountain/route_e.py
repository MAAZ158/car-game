# lanes of the east: plateau web north of the Skyline, web between K2 and K1, slope web between K1 and the hill climb
from route_lib import *
A=[int(q) for q in sys.argv[1:]] or [9,29]
WEBS=[
 web('plateau_e',[(1650,-4640),(1650,-4150),(2150,-3750),(2620,-3780),(2700,-4300),(2700,-4640)],[('skyline_mid',1700,-4050),('skyline_mid',2050,-3780),('skyline_mid',2350,-3570),('skyline_summit',2760,-3900),('skyline_summit',2750,-4250),('skyline_mid',1450,-4100)],165,A[0]),
 web('ktwo_e',[(1480,-3480),(1880,-3640),(2010,-3350),(1950,-3130),(1500,-2900),(1430,-3200)],[('k2',1532,-3554),('k2',1385,-2880),('kagero_pass',1560,-2810),('kagero_pass',1900,-2960),('k1',2067,-3310),('k2',1690,-3640)],138,A[1],lim=.5,CWT=6.),
 # one long lane along the slope from K1's hairpin to the hill climb; the hot spring lies in its middle
 hand('hira',dict(c=(3330,-3285)),dict(k=('k1',3041,-3230),h=('hill_climb',3850,-3400)),['k-c','c-h'],GM=.16,CWT=4.),
]
# lane 2 of the K2 web ran past the junction 2 and cut lane 18: it starts at 2 now, lane 18 goes
w=WEBS[1];L=w['L'];k=[i for i,q in enumerate(L) if q[:2]==(12,13)][0];q=L[k][2];n=w['P'][2];j=min(range(len(q)),key=lambda i:math.dist(q[i],n));L[k]=(2,13,[n]+[tuple(p) for p in q[j+2:]]);w['L']=[q for q in L if q[:2]!=(0,2)]
# the lane to K2's lower leg ran along the road: straight in instead
L=w['L'];k=[i for i,q in enumerate(L) if q[:2]==(6,14)][0];l_,w_,_=RD['k2'];e=l_.interpolate(l_.project(Point(1165,-3024)));w['P'][14]=(e.x,e.y);w['MO'][14-w['n']]=(e.x,e.y,'k2');L[k]=(6,14,[w['P'][6],(1430,-3101),(1400,-3106),(1360,-3108),(1320,-3108),(1280,-3103),(1240,-3088),(1205,-3062),(e.x,e.y)])
pickle.dump(WEBS,open('/home/claude/mtn/webs_e.pkl','wb'))

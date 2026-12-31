# lanes of the middle part. Lake web, pass web (above the bamboo), short cuts between Skyline and K2, and the way down into the ridge circuit's bowl
from route_lib import *
BASE[ZZ>-2728]=np.maximum(BASE[ZZ>-2728],9)
BASE[(XX>262)&(XX<400)&(ZZ>-3160)&(ZZ<-3052)]=9 # rest stop on the pass
WEBS=[
 web('lake_s',[(-1480,-3480),(-560,-3480),(-420,-3440),(-300,-3300),(-250,-3120),(-560,-2990),(-1000,-3130),(-1500,-3130)],[('kagero_pass',-1250,-3080),('kagero_pass',-900,-3010),('kagero_pass',-250,-2930),('k4',-1450,-3180),('kagero_pass',-1050,-3050)],135,int(sys.argv[2]) if len(sys.argv)>2 else 17,CWT=8.),
 web('pass_s',[(-930,-2920),(-300,-2820),(50,-2960),(400,-3080),(700,-2980),(740,-2742),(-930,-2742)],[('market_st',-1000,-2800),('kagero_pass',-700,-2900),('kagero_pass',-200,-2900),('kagero_pass',150,-3120),('kagero_pass',590,-3090)],130,int(sys.argv[1]) if len(sys.argv)>1 else 23),
 web('k2',[(620,-3780),(620,-3400),(1000,-3500),(1350,-3640),(1520,-3840),(1100,-3880)],[('ridge_circuit',640,-3650),('k2',1150,-3380),('k2',1450,-3560),('k2',1300,-3850),('skyline_mid',900,-3950)],135,7,lim=.6,CWT=5.),
 drawn('ring',dict(a=(60,-3482)),dict(s=('ridge_circuit',300,-3364),w=('ridge_circuit',-110,-3425)),
  [('s',(288,-3405),(250,-3430),(190,-3440),(125,-3464),'a'),('a',(5,-3492),(-50,-3512),(-98,-3500),'w')]),
]
# lane 5 of the lake web passed the junction 14 close by and cut two others: it starts there now
L=WEBS[0]['L'];k=[i for i,q in enumerate(L) if q[:2]==(15,20)][0];w=L[k][2];n=WEBS[0]['P'][14];j=min(range(len(w)),key=lambda i:math.dist(w[i],n));L[k]=(14,20,[n]+[tuple(p) for p in w[j+2:]]);WEBS[0]['L']=[q for q in L if q[:2]!=(1,15)]
pickle.dump(WEBS,open('/home/claude/mtn/webs_m.pkl','wb'))

from ramp0 import *
from scipy.interpolate import splprep,splev
cx,cz=C;W=30
pol=lambda a,r:(cx+r*math.cos(math.radians(a)),cz+r*math.sin(math.radians(a)))
im=lambda x,y:(x-650+cx,y-650+cz)
def spl(P,n=240):
    P=np.array(P);t,_=splprep(P.T,s=0,k=3);x=np.array(splev(np.linspace(0,1,n),t)).T;return LineString(x)
def radius(l):
    m=1e9
    for s in np.arange(20,l.length-20,6):
        a,b,c=[np.array(l.interpolate(s+d).coords[0]) for d in(-15,0,15)];A=np.hypot(*(b-a));B_=np.hypot(*(c-b));K=np.hypot(*(c-a));q=abs((b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1]))/2
        if q>1e-6: m=min(m,A*B_*K/(4*q))
    return m
gr=unary_union([l.buffer(r['width']/2) for r,l in rd if r['mode']=='ground' and l.distance(Point(*C))<900])
def test(name,l,y0,y1,flat0=0,flat1=0,up=True):
    L=l.length;S=np.arange(0,L+1,5);run=L-flat0-flat1
    def h(s): 
        t=np.clip((s-flat0)/run,0,1);t=t+0*t;e=.12;f=(t*t/(2*e) if t<e else (t-e/2) if t<1-e else (1-e)-(1-t)**2/(2*e))/(1-e);return y0+(y1-y0)*f
    hit=[(b[0][0],round(b[0][1]),round(b[0][3])) for b in B if b[1].distance(l)<W/2+3]
    low=[(round(s),r['id'],round(h(s)-15-3,1)) for s in np.arange(0,L,10) for r,q in rd if r['mode']=='ground' and q.distance(l.interpolate(s))<r['width']/2+W/2-4 and 1.5<h(s)-15<21]
    d={}
    for s,i,v in low: d.setdefault(i,[]).append((s,v))
    for a_ in [im(530,1030),im(500,862)]: print('  height over side street',round(h(l.project(Point(*a_)))-15,1))
    print(name,'len',round(L),'max grade %',round(max(abs(h(s+5)-h(s))/5 for s in S[:-1])*100,1),'radius',round(radius(l)),'\n hits',len(hit),hit,'\n low over streets',{k:(v[0],v[-1]) for k,v in d.items()})
    return h,hit
on=spl([im(612,1208),im(580,1172),im(549,1120),im(527,1066),im(510,1015),im(490,955),im(458,897),pol(141,262),pol(150,257),pol(160,247),pol(170,232),pol(178,221)])
off=spl([pol(172,221),pol(182,224),pol(191,238),pol(199,254),im(400,480),im(386,400),im(397,320),im(418,262),im(424,232)])
if __name__=='__main__':
    H1,h1=test('on',on,15,75.1,0,36);H2,h2=test('off',off,75.1,15.5,24,0)

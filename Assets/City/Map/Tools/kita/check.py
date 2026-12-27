import sys;from kbase import *
rows=[l.rstrip('\n').split('\t') for l in open('/home/claude/rb/t/kk.txt')]
G=np.array([list(map(float,r[1].split(','))) for r in rows if r[0]=='G']);g=lambda x,z:G[min(max(int((z+1080)//4),0),284),min(max(int((x+2160)//4),0),304)]
def gi(x,z):
    u,v=(x+2162+0)/4-0,(z+1082)/4;u-=1;v-=1;i,j=int(u),int(v);a,b=u-i,v-j;i=min(max(i,0),303);j=min(max(j,0),283);return (G[j,i]*(1-a)+G[j,i+1]*a)*(1-b)+(G[j+1,i]*(1-a)+G[j+1,i+1]*a)*b
P=[(r[2],np.array(r[3:15],float).reshape(4,3),np.array(r[15:18],float)) for r in rows if r[0]=='P'];er=prep(EX.buffer(2));up_={};fl={}
for n,c,s in P:
    if n not in('Street','Yard','Step','Path'): continue
    for u in np.linspace(-.47,.47,7):
        for v in np.linspace(-.47,.47,5):
            q=c[0]+c[1]*u*s[0]+c[2]*s[1]/2+c[3]*v*s[2]
            if er.contains(Point(q[0],q[2])): continue
            d=gi(q[0],q[2])-q[1]
            if n=='Street' and -1404<q[0]<-1204 and -470<q[2]<-420 and q[1]<40: continue
            if d>0: up_.setdefault(n,[]).append((round(d,1),int(q[0]),int(q[2])))
            if d<-6: fl.setdefault(n,[]).append((round(d,1),int(q[0]),int(q[2])))
for n in up_: print('earth above',n,len(up_[n]),sorted(up_[n])[-6:])
for n in fl: print('hangs free',n,len(fl[n]),sorted(fl[n])[:5])

import pickle,cv2,numpy as np,json
from rail4 import at,Y,l,LEN,sup,stops,hit,K,ST,g,gy,LA,lots,rd
from shapely.geometry import LineString,Point,box
from shapely.ops import unary_union
F=cv2.FONT_HERSHEY_SIMPLEX;W,H=1100,1150;x0,z0,k=1000,-330,.40
k=.4;x0=900;im=np.full((H,W,3),(46,42,40),np.uint8)
P=lambda q:np.array([((x-x0)*k*16*1.0,(z-z0)*k*16) for x,z in q]).round().astype(np.int32)
def fill(ge,c):
    for q in getattr(ge,'geoms',[ge]):
        if q.geom_type=='Polygon' and not q.is_empty: cv2.fillPoly(im,[P(q.exterior.coords)]+[P(h.coords) for h in q.interiors],c[::-1],cv2.LINE_AA,4)
fill(ST,(112,116,124))
for u in g['bl']: fill(u,(70,88,116))
fill(LA,(150,130,70))
from rail import nb,name
for u in nb:
    if name(u)[:3] in hit: fill(u,(230,70,60))
fill(l.buffer(13.2,cap_style='flat'),(90,225,150))
for s,t,w in sup:
    c,tt,n=at(s)
    for o in({0} if t=='pillar' else w): q=c+n*o;cv2.circle(im,tuple(map(int,P([q])[0])),int(3.2*16),(255,255,255),-1,cv2.LINE_AA,4)
def lab(t,p,c=(255,255,255)):
    (w,h),_=cv2.getTextSize(t,F,.62,2);x,y=map(int,p);cv2.rectangle(im,(x-7,y-h-8),(x+w+7,y+8),(22,20,18),-1);cv2.putText(im,t,(x,y),F,.62,c[::-1],2,cv2.LINE_AA)
for nm,s,e in stops:
    ln=LineString([at(s+v)[0]+at(s+v)[2]*e*22.6 for v in(-80,-40,0,40,80)]).buffer(9.2,cap_style='flat');fill(ln,(255,170,40));p=P([at(s)[0]])[0]/16;lab('Station',(p[0]+30,p[1]+45),(255,190,80))
def px(s): return P([at(s)[0]])[0]/16
q=px(5);lab('North end',(q[0]+22,q[1]+14));q=px(LEN-5);lab('South end',(q[0]-20,q[1]+42));q=px(1700);lab('4 small buildings go',(q[0]-262,q[1]-36),(255,120,110))
rc=[x for r,x in rd if r['id']=='ring_cross_s'][0];i=rc.intersection(l).centroid;q=P([(i.x,i.y)])[0]/16;lab('under the ring road',(q[0]-90,q[1]-28))
cv2.rectangle(im,(0,0),(W,46),(22,20,18),-1);cv2.putText(im,'Elevated railway: route seen from above',(16,31),F,.85,(255,255,255),2,cv2.LINE_AA)
# cross-sections
C=np.full((620,W,3),(60,48,40),np.uint8);cv2.rectangle(C,(0,0),(W,46),(22,20,18),-1);cv2.putText(C,'How it stands over the road',(16,31),F,.85,(255,255,255),2,cv2.LINE_AA)
u=4.6;gy_=520
def bx(cx,x1,y1,x2,y2,c): cv2.rectangle(C,(int(cx+x1*u),int(gy_-y2*u)),(int(cx+x2*u),int(gy_-y1*u)),c[::-1],-1,cv2.LINE_AA)
def deck(cx,h,train):
    bx(cx,-9,h,9,h+3,(170,172,176));bx(cx,-13.1,h+3,13.1,h+5,(120,124,132))
    for s in(-1,1): bx(cx,s*13.1-(1.2 if s>0 else 0),h+3,s*13.1+(0 if s>0 else 1.2),h+9,(38,56,96));bx(cx,s*12.2-.4,h+9,s*12.2+.4,h+23,(120,128,140))
    bx(cx,-12.6,h+22.4,12.6,h+23.2,(120,128,140));bx(cx,-13.3,h+3.2,13.3,h+3.9,(61,140,255))
    for t in train: bx(cx,t-4.95,h+5.8,t+4.95,h+18,(205,208,214));bx(cx,t-3.9,h+11,t+3.9,h+15.5,(30,34,48));bx(cx,t-4.95,h+7,t+4.95,h+9.4,(236,70,150));bx(cx,t-4.95,h+6,t+4.95,h+7,(40,210,225))
def car(cx,o,c): bx(cx,o-3.7,.6,o+3.7,3,c);bx(cx,o-2.7,3,o+2.7,5,(30,34,44));bx(cx,o-3.5,0,o-2.3,1.2,(15,15,18));bx(cx,o+2.3,0,o+3.5,1.2,(15,15,18))
a=200;bx(a,-43,-1.2,43,0,(78,82,90));bx(a,-43,-1.2,-32,.8,(150,152,158));bx(a,32,-1.2,43,.8,(150,152,158))
for s in(-1,1): bx(a,s*35.7-2.6,0,s*35.7+2.6,24,(186,188,192))
bx(a,-38.5,24,38.5,27.5,(186,188,192));deck(a,27.5,(6.4,));car(a,-14,(220,50,45));car(a,12,(60,130,230))
a=572;bx(a,-41,-1.2,41,0,(78,82,90));bx(a,-10,-1.2,10,.8,(150,152,158));bx(a,-3.5,0,3.5,22,(186,188,192));bx(a,-10,21,10,25,(186,188,192));deck(a,25,(-6.4,));car(a,-26,(240,190,40));car(a,25,(150,90,220))
a=900;bx(a,-24,-1.2,44,.4,(150,152,158));bx(a,-3.5,0,3.5,21,(186,188,192));bx(a,-10,20,10,24,(186,188,192));deck(a,24,(6.4,))
bx(a,13.3,24,31.5,32,(176,178,184));bx(a,17,0,20,24,(176,178,184));bx(a,26,0,29,24,(176,178,184));bx(a,14,45.5,32,47,(38,56,96));bx(a,29,32,30,45.5,(120,160,190))
for i in range(12): bx(a,31.5+i*1.0,0,32.5+i*1.0,24-i*2,(150,152,160))
bx(a,20,32,21,36.5,(240,200,150));bx(a,24,32,25,36.5,(90,200,150))
for x,t1,t2 in((60,'North street:','a frame over the road'),(440,'South avenue: one pillar','on the middle strip'),(790,'Corner station:','stairs up to the platform')): cv2.putText(C,t1,(x,565),F,.62,(255,255,255),2,cv2.LINE_AA);cv2.putText(C,t2,(x,592),F,.62,(205,205,205),1,cv2.LINE_AA)
cv2.imwrite('/tmp/rail.jpg',np.vstack([im,C[:46],C[215:]]),[1,90])

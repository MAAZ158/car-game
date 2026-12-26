from lay import *
# garden with fountain and cafe: between Hotaru Alley and Ginmon Back Street
Gd=blk(-720,2240);zones.append(('garden',Gd));used.append(Gd.buffer(-.5));items.append(('Cafe',-606,2212,W_))
# grand hotel with a forecourt for cars
H=blk(-600,2500);put('Hotel',-612,2530,N,H,True);fc=box(-712,2377,-512,2486);zones.append(('forecourt',fc));used.append(fc)
# theatre facing the roundabout side of Central Avenue
T=blk(-700,1280);(lambda p:put('Theatre',*p,N,T))(snug('Theatre',-650,N,T,(1080,1330)));th=[i for i in items if i[0]=='Theatre']
# car park house
C=blk(-1250,2480);put('Garage',-1300,2470,N,C);dr=box(-1324,2300,-1276,2420);used.append(dr.intersection(C));zones.append(('drive',dr))
def dep(b,zs):
    for z in zs:
        p=snug('Department',z,W_,b,(b.bounds[0]+35,b.bounds[0]+110))
        if p: put('Department',*p,W_,b);print('dep',p);return
dep(blk(-600,2500),range(2455,2700,5));dep(blk(-700,1280),range(1320,1200,-5))
for x,z,ed in((-1260,1650,((N,DORI),(S_,SMALL))),(-760,1650,((N,DORI),(S_,SMALL))),(-440,1650,((N,DORI),(S_,SMALL))),
 (-1260,1460,((S_,DORI),(N,SMALL))),(-760,1460,((S_,DORI),(N,SMALL))),(-440,1460,((S_,DORI),(N,SMALL))),
 (-1250,1820,((N,SMALL),(S_,SMALL))),(-440,1820,((N,SMALL),(S_,SMALL))),(-750,1820,((N,SMALL),(S_,SMALL))),(-1240,1957,((N,SMALL),(S_,SMALL))),(-760,1957,((N,SMALL),(S_,SMALL))),(-440,1957,((N,SMALL),(S_,SMALL))),
 (-1220,2090,((N,SMALL),(S_,SMALL))),(-740,2090,((N,SMALL),(S_,SMALL))),(-440,2090,((N,SMALL),(S_,SMALL))),(-1350,2250,((S_,BACK),(N,SMALL))),(-440,2240,((S_,BACK),(N,SMALL))),
 (-1200,1300,((S_,SMALL),(E_,MARK),(N,BACK))),(-700,1280,((S_,SMALL),(W_,MARK),(N,BACK))),(-600,2500,((N,BACK),(W_,MARK),(E_,BACK))),(-1200,2480,((N,BACK),(E_,MARK),(S_,BACK)))):
    b=blk(x,z);sides=[e for e in ed if e[0][0]!=0]+[e for e in ed if e[0][0]==0]
    # the block's ends look at the wide streets
    if len(ed)==2 and b.bounds[3]-b.bounds[1]>120:
        for f in(E_,W_):
            e=b.bounds[2] if f==E_ else b.bounds[0]
            if abs(e+960)<70: sides.insert(1,(f,['Flagship','Lantern']))
    for f,m in sides: row(b,f,m,lim=90 if b.bounds[1]<1380 else 26)
import collections
print([ (i[0],round(i[1]),round(i[2])) for i in items if i[0] in('Department','Theatre','Hotel','Clock','Garage','Cafe')])
print(collections.Counter(i[0] for i in items),len(items))
pickle.dump((items,zones,KIT,bl,plots),open('lay.pkl','wb'))

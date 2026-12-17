import json, numpy as np, cv2
OUT="../Data"; TER=np.load(f"{OUT}/_ter.npy"); S=1500
T=cv2.resize(TER,(S,S),interpolation=cv2.INTER_AREA)
C=cv2.cvtColor(cv2.imread(f"{OUT}/colormap.png"),cv2.COLOR_BGR2RGB)
C=cv2.resize(C,(S,S),interpolation=cv2.INTER_NEAREST).astype(np.float32)
disp={(106,127,63):(150,180,110),(115,132,74):(232,190,205),(102,92,59):(205,190,140),(102,108,111):(150,150,150),
(195,199,218):(245,245,250),(143,126,95):(240,222,170),(12,84,92):(110,170,210),(148,148,140):(205,200,210),
(115,123,107):(70,70,75),(63,127,107):(150,195,120)}
D=np.zeros_like(C)
for k,v in disp.items():
    m=np.all(np.abs(C-np.array(k))<1,axis=2); D[m]=v
gy,gx=np.gradient(T); shade=np.clip(0.75+(-gx*0.6-gy*0.8)/8*1.0,0.35,1.25)
img=np.clip(D*shade[...,None],0,255).astype(np.uint8)
# contour lines every 100 studs
for lv in range(100,1200,100):
    m=((T[:-1,:]<lv)!=(T[1:,:]<lv)); img[:-1][m]=(img[:-1][m]*0.6).astype(np.uint8)
R=json.load(open(f"{OUT}/roads.json"))["roads"]
col={"ground":(60,60,66),"elevated":(240,180,40),"bridge":(20,20,20),"tunnel":(120,80,170)}
k=S/12000
for r in sorted(R,key=lambda r:["tunnel","ground","bridge","elevated"].index(r["mode"])):
    P=np.array([[(p[0]+6000)*k,(p[2]+6000)*k] for p in r["points"]]).round().astype(np.int32)
    w=max(1,int(round(r["width"]*k)))
    c=col[r["mode"]]
    if r["cls"] in ("pass","skyline","exit","hillclimb") and r["mode"]=="ground": c=(225,120,40)
    if r["mode"]=="tunnel":
        for i in range(0,len(P)-1,4): cv2.line(img,tuple(P[i]),tuple(P[min(i+2,len(P)-1)]),c,w+1,cv2.LINE_AA)
    else:
        if r["mode"]=="elevated": cv2.polylines(img,[P],r["closed"],(90,60,0),w+3,cv2.LINE_AA)
        cv2.polylines(img,[P],r["closed"],c,w+1,cv2.LINE_AA)
M=json.load(open(f"{OUT}/markers.json"))
for s in M["spawns"]: cv2.circle(img,(int((s["pos"][0]+6000)*k),int((s["pos"][2]+6000)*k)),3,(250,215,90),-1)
for d in M["dealership_plots"]:
    c=np.array([d["pos"][0],d["pos"][2]]); f=np.array([d["look"][0],d["look"][2]]); g=np.array([-f[1],f[0]])
    pts=np.array([c+g*a*55+f*b*60 for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]); pts=((pts+6000)*k).round().astype(np.int32)
    cv2.fillPoly(img,[pts],(30,30,40)); fr=((c+f*60+6000)*k).astype(int); cv2.circle(img,tuple(fr),2,(255,80,80),-1)
for d in M["dealership_plots_after_osm"]: x,z=int((d["approx_pos"][0]+6000)*k),int((d["approx_pos"][1]+6000)*k); cv2.rectangle(img,(x-4,z-4),(x+4,z+4),(30,30,40),1)
for c in M["car_spawn_points"]: x,z=int((c["pos"][0]+6000)*k),int((c["pos"][2]+6000)*k); cv2.circle(img,(x,z),3,(40,200,255),-1)
cv2.imwrite(f"{OUT}/preview.png",cv2.cvtColor(img,cv2.COLOR_RGB2BGR))

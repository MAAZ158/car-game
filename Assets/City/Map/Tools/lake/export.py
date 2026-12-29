# Ground of Lake Sakuya as text for BuildLakeGround.luau: only the columns that change, 3 characters each (height in tenths, material by rule)
import pickle,json,numpy as np
from scipy.ndimage import gaussian_filter,distance_transform_edt as edt
T=pickle.load(open('terrain.pkl','rb'));H,H0,s,DR,BR,riv,st,WL,isl=(T[k] for k in('H','H0','s','DR','BR','river','st','WL','isl'))
A=''.join(chr(c) for c in range(35,127) if chr(c) not in '\\`')[:90];r=np.random.RandomState(8);n=gaussian_filter(r.randn(*H.shape),2);n/=n.std();n1=gaussian_filter(r.randn(*H.shape),5);n1/=n1.std()
gz,gx=np.gradient(H,4);sl=np.hypot(gx,gz);calm=gaussian_filter((s<0).astype(float),9) # 1 open water, small = tucked into a bay
brook=(BR<0)&(s>0);up=H-WL
# weathering, as water and time do it: soil is stripped where it is steep, wet dark band at the water line, silt where water stands still, sand where waves reach
m=np.full(H.shape,0);m[(sl+.12*n>.78)]=1                                    # 0 grass, 1 bare rock
land=s>=0;m[land&(up<5+1.2*n)&(st<.55)&(s<15+4*n1)]=2;m[land&(up<1.5+.5*n)]=3;m[land&(up<3+.8*n)&(st>.62)]=1        # 2 sand, 3 wet dark ground
m[land&(BR<5+1.5*n)&(BR>=0)]=3;m[brook]=4                                     # 4 brook (water on dark ground)
bed=~land;m[bed]=np.where(sl[bed]>.55,7,np.where((WL-H[bed]>9)|(calm[bed]<.45),6,5)) # 5 sand, 6 silt, 7 rock
ch=((np.abs(H-H0)>.15)|bed|brook|(land&(s<18)))&~riv&(DR>=30)
rows=[]
for j in range(H.shape[0]):
    i=0
    while i<H.shape[1]:
        if ch[j,i]:
            a=i;t=''
            while i<H.shape[1] and ch[j,i]: v=int(round(H[j,i]*10))+160;t+=A[v//90]+A[v%90]+A[m[j,i]+8*int(bed[j,i])];i+=1
            rows.append([j,a,t])
        else: i+=1
half=0;parts=[[]];size=0
for q in rows:
    if size+len(q[2])+14>170000: parts.append([]);size=0
    parts[-1].append(q);size+=len(q[2])+14
for k,p in enumerate(parts): t=json.dumps(dict(x0=T['X0'],z0=T['Z0'],cell=4,level=WL,letters=A,part=k+1,of=len(parts),rows=p),separators=(',',':'));open('/home/claude/car-game/Assets/City/Map/Data/lake_ground_%d.json'%(k+1),'w').write(t);print('part',k+1,len(t))
print('columns',ch.sum(),'materials',np.bincount(m[ch]),'under water',(bed&ch).sum(),'height',H[ch].min(),H[ch].max(),'deepest',WL-H[bed].min())
np.savez('check.npz',ch=ch,H=H,m=m,bed=bed)

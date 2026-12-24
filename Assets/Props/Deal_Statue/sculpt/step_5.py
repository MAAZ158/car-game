import numpy as np,sys; from PIL import Image
d=dict(np.load(sys.argv[1])); o=sys.argv[2]
for k,fill in(("c",(.52,.503,.491)),("n",(.5,.5,1))): x=d[k][:,:,:3].copy(); x[x[:,:,2]<.2]=fill; d[k]=x
for k in d: d[k]=d[k][:,:,:3].reshape(1024,2,1024,2,3).mean((1,3))
q=d["n"]*2-1; q[:,:,2]=np.maximum(q[:,:,2],.5); d["n"]=q/np.maximum(np.linalg.norm(q,axis=2,keepdims=True),1e-6)*.5+.5
for k,n in(("c",""),("n","_Normal")): Image.fromarray((np.clip(d[k][::-1,:,:3],0,1)*255+.5).astype(np.uint8)).save(o+"/Deal_Statue%s.png"%n,optimize=True)
Image.fromarray(np.full((1024,1024),135,np.uint8)).save(o+"/Deal_Statue_Rough.png",optimize=True)

import bpy,sys,time,numpy as np; sys.path.insert(0,__import__("os").path.dirname(__import__("os").path.abspath(__file__))); import car
t=time.time(); xs,ys,zs,f=car.solid(); print("CK grid",f.shape,time.time()-t); f=np.concatenate([f[:0:-1][:len(xs)-6],f[5:]]) if 0 else f
try: import openvdb as vdb
except Exception: import pyopenvdb as vdb
i0=int(np.argmin(np.abs(xs))); half=f[i0:]; full=np.concatenate([half[:0:-1],half]); print("CK x0",xs[i0])
g=vdb.FloatGrid(1.0); g.copyFromArray(np.clip(full,-.05,.05)); P,T,Q=g.convertToPolygons(isovalue=0.,adaptivity=0.)
P=np.array(P)*car.STEP; P[:,0]-=(half.shape[0]-1)*car.STEP; P[:,1]+=ys[0]; P[:,2]+=zs[0]; print("CK",len(P),len(T),len(Q),P.min(0),P.max(0),time.time()-t)
bpy.ops.wm.read_factory_settings(use_empty=True)
me=bpy.data.meshes.new("car"); me.from_pydata(P.tolist(),[],[list(map(int,q)) for q in Q]+[list(map(int,q)) for q in T]); o=bpy.data.objects.new("car",me); bpy.context.scene.collection.objects.link(o)
import bmesh; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); me.polygons.foreach_set("use_smooth",[True]*len(me.polygons))
m=o.modifiers.new("s","SMOOTH"); m.factor=.5; m.iterations=3; bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier="s")
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1]); print("CK saved",time.time()-t)

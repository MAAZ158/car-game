import bpy,os,json,bmesh
d=os.path.dirname(os.path.abspath(__file__));W=dict(Shops=(17,23),Office=(30,28),Tower=(32,32),High=(40,40));USE=dict(Shops=(2,4,5),Office=(2,3),Tower=(1,2),High=(1,));CUT=3.6;T={}
bpy.ops.wm.read_factory_settings(use_empty=True);keep=[]
for k,vs in USE.items():
    bpy.ops.import_scene.fbx(filepath=d+"/fbx/Tokyo_%s.fbx"%k)
    for o in [o for o in bpy.data.objects if o not in keep]:
        v,what=o.name.split("_")[1:3]
        if int(v[1:]) not in vs or what=="Walls":bpy.data.objects.remove(o);continue
        me=o.data;me.transform(o.matrix_world);o.matrix_world.identity()
        bm=bmesh.new();bm.from_mesh(me);key={};par=list(range(len(bm.verts)))
        def fd(a):
            while par[a]!=a:par[a]=par[par[a]];a=par[a]
            return a
        bm.verts.ensure_lookup_table()
        for x in bm.verts:
            q=tuple(round(c,3) for c in x.co)
            if q in key:par[fd(x.index)]=fd(key[q])
            else:key[q]=x.index
        for e in bm.edges:par[fd(e.verts[0].index)]=fd(e.verts[1].index)
        g={}
        for x in bm.verts:g.setdefault(fd(x.index),[]).append(x)
        w,dd=W[k];cut=0;lo=[1e9]*3;hi=[-1e9]*3
        gone=[]
        for c in g.values():
            out=max(max(abs(x.co.x)/.28-w,abs(x.co.y)/.28-dd) for x in c)
            if out>CUT:gone+=c;cut+=1
            else:
                for x in c:
                    for a in range(3):lo[a]=min(lo[a],x.co[a]);hi[a]=max(hi[a],x.co[a])
        bmesh.ops.delete(bm,geom=gone,context="VERTS");bm.to_mesh(me);bm.free()
        o.name="%sT_%s_%s"%(k,v,what);me.name=o.name;keep.append(o)
        S=[(hi[a]-lo[a])/.28 for a in range(3)];C=[(hi[a]+lo[a])/.56 for a in range(3)]
        T[o.name]=[round(x,3) for x in (S[0],S[2],S[1],-C[0],C[2],C[1])];print("TRIM",o.name,"cut",cut,"of",len(g),T[o.name])
bpy.ops.object.select_all(action="DESELECT")
for o in keep:o.select_set(True)
bpy.context.view_layer.objects.active=keep[0]
bpy.ops.export_scene.fbx(filepath=d+"/fbx/Tokyo_Track.fbx",use_selection=True,apply_unit_scale=True,apply_scale_options="FBX_SCALE_ALL",bake_space_transform=True,axis_forward="-Z",axis_up="Y",mesh_smooth_type="OFF",path_mode="STRIP")
open(d+"/track.lua","w").write("\n".join("\t%s = { %s },"%(k,", ".join("%g"%x for x in v)) for k,v in T.items()))

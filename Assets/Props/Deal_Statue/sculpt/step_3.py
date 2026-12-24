# low mesh: drape.blend + plain car -> visible faces only -> decimate -> uv ; saves low.blend
import bpy,sys,time,math,random,bmesh,numpy as np; from mathutils import Vector,Matrix; from mathutils.bvhtree import BVHTree
a=sys.argv[sys.argv.index("--")+1:]; t0=time.time(); bpy.ops.wm.open_mainfile(filepath=a[0]); S=bpy.context.scene
with bpy.data.libraries.load(a[1]) as (s,d): d.objects=["car"]
low=d.objects[0]; low.name="lowcar"; S.collection.objects.link(low); TILT=math.radians(6.5); low.data.transform(Matrix.Translation((0,0,2.15*math.tan(TILT)+.092))@Matrix.Rotation(-TILT,4,'X')@Matrix.Diagonal((1.07,1,1.07,1)))
def ap(o,n): bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier=n)
hi=bpy.data.objects["drape"]; dg=bpy.context.evaluated_depsgraph_get(); cl=bpy.data.objects.new("lowcloth",hi.data.copy()); S.collection.objects.link(cl)
m=cl.modifiers.new("s","SMOOTH"); m.iterations=3; ap(cl,"s"); sheet=cl.data.copy(); m=cl.modifiers.new("t","SOLIDIFY"); m.thickness=.04; m.offset=1; ap(cl,"t")
W=[bpy.data.objects[n] for n in("wedge","block","plinth")]
v=[];f=[]
for o in [low,cl]+W:
    k=len(v); v+=[p.co.copy() for p in o.data.vertices]; f+=[[i+k for i in p.vertices] for p in o.data.polygons]
bv=BVHTree.FromPolygons(v,f); random.seed(1); D=[]
for i in range(72):
    z=-.42+1.4*(i+.5)/72; r=math.sqrt(max(0,1-min(z,.999)**2)); t=i*2.39996; D.append(Vector((r*math.cos(t),r*math.sin(t),z)).normalized())
def cull(o,rings,keep=()):
    me=o.data; vis=[p.index in keep for p in me.polygons]
    for p in me.polygons:
        c=p.center+p.normal*.004
        for q in D:
            if q.dot(p.normal)>.03 and bv.ray_cast(c,q)[0] is None: vis[p.index]=True; break
    bm=bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); on={bm.faces[i] for i,x in enumerate(vis) if x}
    for _ in range(rings): on|={g for f in on for w in f.verts for g in w.link_faces}
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if f not in on],context='FACES')
    seen=set(); drop=[]                                              # crumbs
    for f0 in bm.faces:
        if f0 in seen: continue
        st=[f0]; seen.add(f0); isl=[]
        while st:
            g=st.pop(); isl.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h not in seen: seen.add(h); st.append(h)
        if (len(isl)<20 if o is cl and keep else sum(g.calc_area() for g in isl)<.05): drop+=isl
    bmesh.ops.delete(bm,geom=drop,context='FACES'); bmesh.ops.triangulate(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); print("CK cull",o.name,len(me.polygons),round(time.time()-t0),flush=True)
cull(low,2)
def deci(o,n):
    for _ in range(3):
        k=len(o.data.polygons)
        if k<=n: break
        m=o.modifiers.new("d","DECIMATE"); m.ratio=n/k; ap(o,"d"); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm,faces=bm.faces); bmesh.ops.dissolve_degenerate(bm,dist=.0005,edges=bm.edges); bm.to_mesh(o.data); bm.free()
    print("CK low",o.name,len(o.data.polygons))
deci(low,int(a[3])); cl.data=sheet; bm=bmesh.new(); bm.from_mesh(sheet); bmesh.ops.triangulate(bm,faces=bm.faces); bm.to_mesh(sheet); bm.free(); deci(cl,int(a[4]))
m=cl.modifiers.new("t","SOLIDIFY"); m.thickness=.045; m.offset=-.3; sc=[(p.center.copy(),p.normal.copy()) for p in sheet.polygons]; ap(cl,"t"); k=len(sc)
P_=cl.data.polygons; far=lambda o:sum((P_[i+o].center-sc[i][0]).dot(sc[i][1]) for i in range(k)); o_=0 if far(0)>far(k) else k; v=[];f=[]
for o in [low,cl]+W:
    q=len(v); v+=[p.co.copy() for p in o.data.vertices]; f+=[[i+q for i in p.vertices] for p in o.data.polygons]
bv=BVHTree.FromPolygons(v,f); cull(cl,0,set(range(o_,o_+k)))
for o in(low,cl):
    bm=bmesh.new(); bm.from_mesh(o.data); seen=set()
    for f0 in bm.faces:
        if f0 in seen: continue
        st=[f0]; seen.add(f0); isl=[]
        while st:
            g=st.pop(); isl.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h not in seen: seen.add(h); st.append(h)
        c=sum((g.calc_center_median() for g in isl),Vector())/len(isl); print("CK low island",o.name,len(isl),round(sum(g.calc_area() for g in isl),3),[round(x,2) for x in c])
    bm.free()
for o in W: 
    c=o.copy(); c.data=o.data.copy(); c.name="low"+o.name; S.collection.objects.link(c); bm=bmesh.new(); bm.from_mesh(c.data)
    if o.name!="wedge": bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.normal.z<-.9],context='FACES')
    bmesh.ops.triangulate(bm,faces=bm.faces); bm.to_mesh(c.data); bm.free()
bpy.ops.wm.save_as_mainfile(filepath=a[2]); print("CK done",time.time()-t0)

import bpy,sys,time,math,numpy as np; from mathutils import Vector,Matrix; from mathutils.bvhtree import BVHTree
a=sys.argv[sys.argv.index("--")+1:]; t0=time.time(); bpy.ops.wm.open_mainfile(filepath=a[0]); S=bpy.context.scene; car=bpy.data.objects["car"]
TILT=math.radians(6.5); YB=2.15; M=Matrix.Translation((0,0,YB*math.tan(TILT)+.092))@Matrix.Rotation(-TILT,4,'X')@Matrix.Diagonal((1.07,1,1.07,1)); car.data.transform(M)
plane=lambda y:(YB-y)*math.tan(TILT)+.10
def poly(name,v,f):
    m=bpy.data.meshes.new(name); m.from_pydata(v,[],f); o=bpy.data.objects.new(name,m); S.collection.objects.link(o); return o
w=poly("wedge",[(-1.34,-2.0,0),(1.34,-2.0,0),(1.10,2.04,0),(-1.10,2.04,0),(-1.09,-1.50,plane(-1.50)),(1.09,-1.66,plane(-1.66)),(-1.09,1.9,plane(1.9)),(1.09,1.9,plane(1.9))],[(0,1,5,4),(1,2,7,5),(2,3,6,7),(3,0,4,6),(4,5,7,6)])
def box(n,a,b,z0,z1): return poly(n,[(x,y,z) for z in(z0,z1) for x,y in((-a,-b),(a,-b),(a,b),(-a,b))],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
blk=box("block",1.38,2.06,-1.05,0); pl=box("plinth",1.50,2.20,-1.23,-1.05)
c2=car.copy(); c2.data=car.data.copy(); c2.name="coll"; S.collection.objects.link(c2); d=c2.modifiers.new("d","DECIMATE"); d.ratio=.08; bpy.context.view_layer.objects.active=c2; bpy.ops.object.modifier_apply(modifier="d"); print("CK coll",len(c2.data.polygons),time.time()-t0)
def coll(o,fr):
    o.modifiers.new("c","COLLISION"); o.collision.thickness_outer=.012; o.collision.thickness_inner=.10; o.collision.cloth_friction=fr
coll(c2,30); coll(w,40); coll(blk,30)
q=.036; W=2.62; Y1=3.65; nx=int(2*W/q)+1; ny=int((Y1+.6)/q)+1; v=[];keep={}
front=lambda x: -.28+(.62*(abs(x)/1.5)**1.7 if x>0 else .80*(abs(x)/1.5)**1.5)
for i in range(nx):
    for j in range(ny):
        x=-W+i*q; f0=front(x); y=f0+(Y1-f0)*j/(ny-1); keep[i,j]=len(v); v.append((x,y,0))
F=[(keep[i,j],keep[i+1,j],keep[i+1,j+1],keep[i,j+1]) for i in range(nx-1) for j in range(ny-1)]
bv=BVHTree.FromObject(c2,bpy.context.evaluated_depsgraph_get()); h=lambda x,y:(lambda r: r[0].z if r[0] else 0)(bv.ray_cast(Vector((x,y,9)),Vector((0,0,-1)))); z0=h(0,.3)+.03
sl=math.tan(TILT)*.9; CX=.80; wav=lambda x,y:(lambda r,t: float(a[4])*min(1,max(0,(r-.7)/.7))*min(1,max(0,(y-.05)/.7))*math.sin(11*t+1.7*math.sin(2*t+.6)+.8))(math.hypot(x/1.0,(y-.6)/1.35),math.atan2((y-.6)/1.35,x)); v=[(x*CX,.3+(y-.3)*(CX if y>.3 else 1),z0+.03-(y-.3)*sl+wav(x,y)+.24*min(1,max(0,(math.hypot(x,(y-.6)/1.35)-.75)/.7))) for x,y,_ in v]; cl=poly("cloth",v,F); g=cl.vertex_groups.new(name="pin"); g.add([k for k,p in enumerate(v) if abs(p[0])<.40 and .35<p[1]<.85],1,'REPLACE')
m=cl.modifiers.new("cl","CLOTH"); s=m.settings; s.quality=7; s.mass=.5; s.tension_stiffness=s.compression_stiffness=18; s.shear_stiffness=8; s.bending_stiffness=9; s.tension_damping=s.compression_damping=12; s.bending_damping=2; s.air_damping=2; s.vertex_group_mass="pin"; s.shrink_min=float(a[3])
k=m.collision_settings; k.collision_quality=3; k.distance_min=.014; k.use_self_collision=a[5]=='1'; k.self_distance_min=.02; k.self_friction=4; N=int(a[2]); m.point_cache.frame_start=1; m.point_cache.frame_end=N; S.frame_start=1; S.frame_end=N; print("CK cloth",len(v))
for f in range(1,N+1):
    S.frame_set(f)
    if f%20==0: print("CK frame",f,round(time.time()-t0),flush=True)
me=bpy.data.meshes.new_from_object(cl.evaluated_get(bpy.context.evaluated_depsgraph_get())); o=bpy.data.objects.new("drape",me); S.collection.objects.link(o); bpy.data.objects.remove(cl); bpy.data.objects.remove(c2)
for o_ in (w,blk):
    for mm in list(o_.modifiers): o_.modifiers.remove(mm)
z=np.array([p.co[:] for p in me.vertices]); print("CK drape",z.min(0),z.max(0)); me.polygons.foreach_set("use_smooth",[True]*len(me.polygons))
x=o.modifiers.new("s","SMOOTH"); x.iterations=3; y=o.modifiers.new("t","SOLIDIFY"); y.thickness=.035; y.offset=-.3; b=o.modifiers.new("b","SUBSURF"); b.levels=b.render_levels=1
bpy.ops.wm.save_as_mainfile(filepath=a[1]); print("CK done",time.time()-t0)

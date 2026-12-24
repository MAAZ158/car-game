# bake: low.blend -> textures + npz
import bpy,sys,time,math,numpy as np; from mathutils import Matrix,Vector
a=sys.argv[sys.argv.index("--")+1:]; t0=time.time(); bpy.ops.wm.open_mainfile(filepath=a[0]); S=bpy.context.scene; out=a[1]; N=2048; K=.56; TOP=1.23
bpy.data.objects.remove(bpy.data.objects["lowcar_dummy"]) if "lowcar_dummy" in bpy.data.objects else None
HI=[bpy.data.objects[n] for n in("car","drape","wedge","block","plinth")]; LO=[bpy.data.objects["low"+n] for n in("car","cloth","wedge","block","plinth")]
for o in HI[3:]: b=o.modifiers.new("b","BEVEL"); b.width=.018; b.segments=3; o.data.polygons.foreach_set("use_smooth",[False]*len(o.data.polygons)); b.harden_normals=False
M=Matrix.Scale(K,4)@Matrix.Translation((0,0,TOP))
for o in HI+LO: o.data.transform(M)
for o in HI: 
    for m in o.modifiers:
        if m.type=="SOLIDIFY": m.thickness*=K
        if m.type=="BEVEL": m.width*=K
for i,o in enumerate(LO):
    g=o.data.attributes.new("grp","INT","FACE"); g.data.foreach_set("value",[i]*len(o.data.polygons))
bpy.ops.object.select_all(action='DESELECT')
for o in LO: o.select_set(True)
bpy.context.view_layer.objects.active=LO[0]; bpy.ops.object.join(); low=LO[0]; me=low.data
import bmesh; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
me.polygons.foreach_set("use_smooth",[True]*len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(62))
if not me.uv_layers: me.uv_layers.new(name="UVMap")
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(58),island_margin=.004,area_weight=0,correct_aspect=True,scale_to_bounds=False); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT'); gg=[x.value for x in me.attributes['grp'].data]; ud=me.uv_layers.active.data
[setattr(ud[l],'uv',ud[l].uv*(1.5,.92,.72,.72,.72)[gg[p.index]]) for p in me.polygons for l in p.loop_indices]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.pack_islands(margin=.004,rotate=True); bpy.ops.object.mode_set(mode='OBJECT')
uv=np.zeros(len(me.loops)*2); me.uv_layers.active.data.foreach_get("uv",uv); uv=uv.reshape(-1,2); print("CK uv",uv.min(0),uv.max(0),"islands area",sum(abs(np.cross(uv[p.loop_start+1]-uv[p.loop_start],uv[p.loop_start+2]-uv[p.loop_start])) for p in me.polygons)/2)
# marble: grey-white stone with thin darker veins running one way, worked out in space so that it has no seams
m=bpy.data.materials.new("marble"); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); n=lambda t,**k:(lambda x:[setattr(x,q,w) for q,w in k.items()] and x or x)(nt.nodes.new(t)); L=nt.links.new
g=n("ShaderNodeNewGeometry"); mp=n("ShaderNodeMapping"); mp.inputs["Rotation"].default_value=(.75,.45,.5); L(g.outputs["Position"],mp.inputs[0])
def noise(sc,det,dis,src): x=n("ShaderNodeTexNoise"); x.inputs["Scale"].default_value=sc; x.inputs["Detail"].default_value=det; x.inputs["Distortion"].default_value=dis; L(src,x.inputs["Vector"]); return x.outputs[0]
def math_(op,p,q=None):
    x=n("ShaderNodeMath",operation=op)
    for i,z in enumerate((p,q)):
        if z is None: continue
        if isinstance(z,(int,float)): x.inputs[i].default_value=z
        else: L(z,x.inputs[i])
    return x.outputs[0]
dt=n("ShaderNodeSeparateXYZ"); L(g.outputs["Position"],dt.inputs[0]); X_,Y_,Z_=dt.outputs
def lines(freq,amp,sc,w,ph,mk):                                     # thin veins running up to the right on every side, bent and broken up by noise
    u=math_("ADD",math_("MULTIPLY",math_("ADD",math_("ADD",math_("MULTIPLY",X_,-.80),math_("MULTIPLY",Y_,-.62)),math_("MULTIPLY",Z_,1.0)),freq),math_("ADD",ph,math_("MULTIPLY",noise(sc,7,.0,g.outputs["Position"]),amp)))
    k=n("ShaderNodeMath",operation="POWER"); L(math_("MAXIMUM",math_("SUBTRACT",1,math_("DIVIDE",math_("ABSOLUTE",math_("SINE",u)),w)),0),k.inputs[0]); k.inputs[1].default_value=1.6; q=noise(mk,3,0,mp.outputs[0]); return math_("MULTIPLY",k.outputs[0],math_("MAXIMUM",math_("MULTIPLY",math_("SUBTRACT",q,.30),3.2),0))
v1=lines(5.6,6.2,1.5,.085,0,1.7); v3=lines(5.6,6.2,1.5,.45,0,1.7); v2=lines(10.5,8,2.3,.10,1.3,2.6); cloud=noise(2.6,6,.3,mp.outputs[0])
oi=n("ShaderNodeObjectInfo"); soft=math_("SUBTRACT",1,math_("MULTIPLY",oi.outputs["Object Index"],.72))      # the car and the cloth: only a breath of veins, or they look dirty
veins=math_("MULTIPLY",soft,math_("ADD",math_("ADD",math_("MULTIPLY",v1,.24),math_("MULTIPLY",v2,.11)),math_("MULTIPLY",v3,.04)))
val=math_("SUBTRACT",math_("ADD",math_("ADD",.76,math_("MULTIPLY",oi.outputs["Object Index"],.04)),math_("MULTIPLY",cloud,.12)),veins)
ao=n("ShaderNodeAmbientOcclusion"); ao.samples=12; ao.inputs["Distance"].default_value=.22; ac=math_("ADD",.55,math_("MULTIPLY",math_("POWER",ao.outputs["AO"],1.15),.47)); val=math_("MINIMUM",math_("MULTIPLY",val,ac),1)
co=n("ShaderNodeCombineColor"); L(val,co.inputs[0]); L(math_("MULTIPLY",val,.968),co.inputs[1]); L(math_("MULTIPLY",val,.945),co.inputs[2]); em=n("ShaderNodeEmission"); L(co.outputs[0],em.inputs[0]); o=n("ShaderNodeOutputMaterial"); L(em.outputs[0],o.inputs[0])
HI[0].pass_index=HI[1].pass_index=1
for h in HI: h.data.materials.clear(); h.data.materials.append(m)
lm=bpy.data.materials.new("low"); lm.use_nodes=True; me.materials.clear(); me.materials.append(lm); tn=lm.node_tree.nodes.new("ShaderNodeTexImage"); lm.node_tree.nodes.active=tn
S.render.engine="CYCLES"; S.cycles.device="CPU"; low.hide_render=False; B=S.render.bake; B.use_selected_to_active=True; B.cage_extrusion=.035; B.max_ray_distance=.22; B.margin=12
bpy.ops.object.select_all(action='DESELECT')
for h in HI: h.select_set(True)
low.select_set(True); bpy.context.view_layer.objects.active=low; low.visible_diffuse=low.visible_shadow=False; low.visible_glossy=low.visible_transmission=False
P={}
for k,ty,sm in(("n","NORMAL",4),("c","EMIT",8)):
    im=bpy.data.images.new(k,N,N,float_buffer=True); im.colorspace_settings.name="Non-Color"; tn.image=im; S.cycles.samples=sm; bpy.ops.object.bake(type=ty); px=np.zeros(N*N*4,np.float32); im.pixels.foreach_get(px); P[k]=px.reshape(N,N,4); print("CK bake",k,round(time.time()-t0),flush=True)
ln=np.array([l.normal[:] for l in me.corner_normals]) if 0 else np.zeros(len(me.loops)*3)
if ln.size: me.corner_normals.foreach_get("vector",ln)
co=np.array([v.co[:] for v in me.vertices]); tri=np.array([p.vertices[:] for p in me.polygons]); grp=np.zeros(len(tri),int); me.attributes["grp"].data.foreach_get("value",grp)
np.savez_compressed(out+"/statue.npz",v=co.astype(np.float32),f=tri.astype(np.int16),uv=uv.astype(np.float32),n=ln.reshape(-1,3).astype(np.float32),g=grp.astype(np.int8)); np.savez(a[2],n=P["n"],c=P["c"]); print("CK done",len(tri),co.min(0),co.max(0),time.time()-t0)

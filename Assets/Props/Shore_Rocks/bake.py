# bakes the rocks' shared picture: PBR colour, roughness, normal; weathering by height, slope and hollows; ambient occlusion
import sys,bpy,numpy as np,os
from mathutils import Vector
P=__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/'
N=1024;bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.samples=64;S.render.bake.margin=10
imgs={k:bpy.data.images.new(k,N,N,float_buffer=True) for k in('col','rough','nor')}
for k in('rough','nor'): imgs[k].colorspace_settings.name='Non-Color'
imgs['col'].colorspace_settings.name='Non-Color'
m=bpy.data.materials.new('r');m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();L=nt.links;n=lambda t,**k:(lambda x:([setattr(x,a,b) for a,b in k.items()],x)[1])(nt.nodes.new(t))
def val(s,i,v): s.inputs[i].default_value=v;return s
def mix(a,b,f,mode='MIX'):
    x=n('ShaderNodeMix',data_type='RGBA',blend_type=mode)
    for i,v in((0,f),(6,a),(7,b)):
        if hasattr(v,'is_output'): L.new(v,x.inputs[i])
        else: x.inputs[i].default_value=v if i==0 else (*v,1)
    return x.outputs[2]
def ramp(v,a,b): x=n('ShaderNodeMapRange');L.new(v,x.inputs[0]);x.inputs[1].default_value=a;x.inputs[2].default_value=b;return x.outputs[0]
def mul(a,b,op='MULTIPLY'):
    x=n('ShaderNodeMath',operation=op)
    for i,v in((0,a),(1,b)): L.new(v,x.inputs[i]) if hasattr(v,'is_output') else setattr(x.inputs[i],'default_value',v)
    return x.outputs[0]
tc=n('ShaderNodeTexCoord');geo=n('ShaderNodeNewGeometry');sep=n('ShaderNodeSeparateXYZ');L.new(tc.outputs['Object'],sep.inputs[0]);sn=n('ShaderNodeSeparateXYZ');L.new(geo.outputs['Normal'],sn.inputs[0])
def noise(sc,det=8,dist=0): x=n('ShaderNodeTexNoise');L.new(tc.outputs['Object'],x.inputs['Vector']);x.inputs['Scale'].default_value=sc;x.inputs['Detail'].default_value=det;x.inputs['Distortion'].default_value=dist;return x.outputs[0]
big,mid,fine=noise(1.3),noise(5,10,.6),noise(26,6);cr=n('ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE');nv=n('ShaderNodeTexNoise');L.new(tc.outputs['Object'],nv.inputs['Vector']);nv.inputs['Scale'].default_value=2.4;nv.inputs['Detail'].default_value=8;va=n('ShaderNodeVectorMath',operation='SCALE');L.new(nv.outputs[1],va.inputs[0]);va.inputs['Scale'].default_value=1.5;vb=n('ShaderNodeVectorMath',operation='ADD');L.new(tc.outputs['Object'],vb.inputs[0]);L.new(va.outputs[0],vb.inputs[1]);L.new(vb.outputs[0],cr.inputs['Vector']);cr.inputs['Scale'].default_value=.95;c0=mul(1,ramp(cr.outputs[0],0,.022),'SUBTRACT');crack=mul(1,mul(c0,ramp(noise(1.7),.50,.62)),'SUBTRACT') # a few broken, wandering cracks
ao=n('ShaderNodeAmbientOcclusion',samples=32);ao.inputs['Distance'].default_value=.7;occ=ao.outputs['AO'];edge=ramp(geo.outputs['Pointiness'],.50,.60);hollow=ramp(geo.outputs['Pointiness'],.50,.42)
c=mix((.095,.095,.09),(.30,.29,.265),ramp(mid,.3,.72));c=mix(c,(.25,.20,.145),mul(ramp(big,.50,.72),.6));c=mix(c,(.10,.10,.10),mul(mul(1,crack,'SUBTRACT'),.55)) # stone, iron stain, cracks
c=mix(c,(.44,.43,.39),mul(edge,.4))                                       # worn, pale edges
c=mix(c,(.09,.085,.075),mul(hollow,.6))                                     # dirt in hollows
moss=mul(mul(ramp(sn.outputs[2],.35,.85),ramp(noise(3.1),.40,.56)),ramp(sep.outputs[2],.3,.55));c=mix(c,(.115,.165,.035),mul(moss,.85))   # moss above, where it stays damp
lich=mul(ramp(noise(9,4),.66,.72),ramp(sep.outputs[2],.4,.8));c=mix(c,(.42,.43,.33),mul(lich,.45))                                        # pale lichen spots
wob=mul(ramp(noise(4),0,1),.16);wet=ramp(mul(sep.outputs[2],wob,'SUBTRACT'),.34,.20);c=mix(c,(.045,.052,.04),mul(wet,.78));line=mul(ramp(mul(sep.outputs[2],wob,'SUBTRACT'),.30,.35),ramp(mul(sep.outputs[2],wob,'SUBTRACT'),.42,.37));c=mix(c,(.40,.39,.35),mul(line,.4)) # wet dark foot, pale water line
c=mix(c,(0,0,0),mul(mul(1,occ,'SUBTRACT'),.75));gm=n('ShaderNodeGamma');L.new(c,gm.inputs[0]);gm.inputs[1].default_value=1/2.2
rg=mul(mul(.93,mul(wet,.62),'SUBTRACT'),mul(ramp(fine,.3,.7),.06),'SUBTRACT')
bp=n('ShaderNodeBump');bp.inputs['Distance'].default_value=.05;hh=mul(mul(mul(mid,.7),mul(fine,.22),'ADD'),mul(crack,.5),'ADD');L.new(hh,bp.inputs['Height']);bp.inputs['Strength'].default_value=.8
em=n('ShaderNodeEmission');bs=n('ShaderNodeBsdfPrincipled');L.new(bp.outputs[0],bs.inputs['Normal']);out=n('ShaderNodeOutputMaterial');ti=n('ShaderNodeTexImage');nt.nodes.active=ti
for v in(1,2,3):
    with bpy.data.libraries.load(P+'Blender/Shore_Rocks_V%d.blend'%v) as (a,b): b.objects=[o for o in a.objects if o=='Body' or o.startswith('Body')]
    o=[x for x in b.objects if x][0];S.collection.objects.link(o);o.data.materials.clear();o.data.materials.append(m);bpy.context.view_layer.objects.active=o;[x.select_set(x==o) for x in S.objects];[setattr(x,'hide_render',x!=o) for x in S.objects]
    for k,src in(('col',gm.outputs[0]),('rough',rg),('nor',None)):
        ti.image=imgs[k];nt.nodes.active=ti;ti.select=True;S.render.bake.use_clear=v==1
        if src is not None: L.new(src,em.inputs[0]);L.new(em.outputs[0],out.inputs[0]);bpy.ops.object.bake(type='EMIT')
        else: L.new(bs.outputs[0],out.inputs[0]);bpy.ops.object.bake(type='NORMAL')
import cv2
for k,f in(('col',''),('rough','_Rough'),('nor','_Normal')):
    a=np.zeros(N*N*4,np.float32);imgs[k].pixels.foreach_get(a);a=np.clip(a.reshape(N,N,4)[::-1,:,:3],0,1);a=(a*255+.5).astype(np.uint8);cv2.imwrite(P+'Textures/Shore_Rock%s.png'%f,a[...,0] if k=='rough' else a[...,::-1])
